
from flask import (
    Blueprint,
    render_template,
    redirect,
    url_for,
    flash,
    current_app,
    request,
    abort
)

from flask_login import login_required, current_user

from app.extensions import db
from app.models import Ticket, TicketWorkNote, User
from app.tickets.forms import TicketForm
from app.auth.decorators import role_required


tickets = Blueprint("tickets", __name__, url_prefix="/tickets")


ALLOWED_STATUSES = [
    "Open",
    "Assigned",
    "In Progress",
    "Resolved",
    "Closed"
]

ALLOWED_PRIORITIES = [
    "Low",
    "Medium",
    "High",
    "Critical"
]


# --------------------------------------------------
# Helper: Check whether an agent can access a ticket
# --------------------------------------------------

def agent_can_access(ticket):

    if current_user.role == "agent":
        return ticket.assigned_to_id == current_user.id

    return True


# --------------------------------------------------
# 1. Employee: Display tickets created by employee
# --------------------------------------------------

@tickets.route("/")
@login_required
@role_required("employee")
def list_tickets():

    employee_tickets = (
        Ticket.query
        .filter_by(requester_id=current_user.id)
        .order_by(Ticket.created_at.desc())
        .all()
    )

    return render_template(
        "tickets/list.html",
        tickets=employee_tickets
    )


# --------------------------------------------------
# 2. Employee: Create a new ticket
# --------------------------------------------------

@tickets.route("/new", methods=["GET", "POST"])
@login_required
@role_required("employee")
def create_ticket():

    form = TicketForm()

    if form.validate_on_submit():

        ticket = Ticket(
            title=form.title.data.strip(),
            description=form.description.data.strip(),
            category=form.category.data,
            priority=form.priority.data,
            status="Open",
            requester_id=current_user.id
        )

        try:

            db.session.add(ticket)
            db.session.flush()

            ticket.ticket_number = f"ITSM-{1000 + ticket.id}"

            db.session.commit()

            flash(
                f"Ticket {ticket.ticket_number} created successfully!",
                "success"
            )

            return redirect(url_for("tickets.list_tickets"))

        except Exception:

            db.session.rollback()

            current_app.logger.exception("Ticket creation failed")

            flash(
                "Unable to create the ticket. Please try again.",
                "danger"
            )

    return render_template(
        "tickets/create.html",
        form=form
    )


# --------------------------------------------------
# 3. View ticket details
# --------------------------------------------------

@tickets.route("/<int:ticket_id>")
@login_required
def ticket_detail(ticket_id):

    ticket = Ticket.query.get_or_404(ticket_id)

    # Employees can only view their own tickets
    if current_user.role == "employee":

        if ticket.requester_id != current_user.id:
            abort(403)

    # Agents can only view tickets assigned to them
    if not agent_can_access(ticket):
        abort(403)

    # Fetch agents for the Admin assignment dropdown
    agents = []

    if current_user.role == "admin":

        agents = (
            User.query
            .filter_by(role="agent")
            .order_by(User.name.asc())
            .all()
        )

    return render_template(
        "tickets/detail.html",
        ticket=ticket,
        agents=agents
    )


# --------------------------------------------------
# 4. Admin/Agent: Manage tickets
# --------------------------------------------------

@tickets.route("/manage")
@login_required
@role_required("admin", "agent")
def manage_tickets():

    try:

        query = Ticket.query

        # Admin can see all tickets
        # Agent can see only assigned tickets
        if current_user.role == "agent":

            query = query.filter_by(
                assigned_to_id=current_user.id
            )

        all_tickets = (
            query
            .order_by(Ticket.created_at.desc())
            .all()
        )

        current_app.logger.info(
            "Tickets visible to %s: %s",
            current_user.email,
            len(all_tickets)
        )

        return render_template(
            "tickets/manage.html",
            tickets=all_tickets
        )

    except Exception:

        current_app.logger.exception(
            "Unable to retrieve tickets"
        )

        flash(
            "Unable to load support tickets.",
            "danger"
        )

        return redirect(url_for("dashboard.index"))


# --------------------------------------------------
# 5. Admin: Assign ticket to an agent
# --------------------------------------------------

@tickets.route("/<int:ticket_id>/assign", methods=["POST"])
@login_required
@role_required("admin")
def assign_ticket(ticket_id):

    ticket = Ticket.query.get_or_404(ticket_id)

    agent_id = request.form.get(
        "agent_id", ""
    ).strip()

    try:

        if agent_id:

            # Verify selected user is actually an agent
            agent = User.query.filter_by(
                id=agent_id,
                role="agent"
            ).first()

            if not agent:

                flash(
                    "Please select a valid agent.",
                    "danger"
                )

                return redirect(
                    url_for(
                        "tickets.ticket_detail",
                        ticket_id=ticket.id
                    )
                )

            ticket.assigned_to_id = agent.id

            flash(
                f"Ticket assigned to {agent.name} successfully!",
                "success"
            )

        else:

            # Empty selection removes the assignment
            ticket.assigned_to_id = None

            flash(
                "Ticket assignment removed successfully.",
                "success"
            )

        db.session.commit()

    except Exception:

        db.session.rollback()

        current_app.logger.exception(
            "Ticket assignment failed"
        )

        flash(
            "Unable to assign the ticket.",
            "danger"
        )

    return redirect(
        url_for(
            "tickets.ticket_detail",
            ticket_id=ticket.id
        )
    )


# --------------------------------------------------
# 6. Admin: Update ticket priority
# --------------------------------------------------

@tickets.route("/<int:ticket_id>/priority", methods=["POST"])
@login_required
@role_required("admin")
def update_priority(ticket_id):

    ticket = Ticket.query.get_or_404(ticket_id)

    new_priority = request.form.get(
        "priority", ""
    ).strip()

    if new_priority not in ALLOWED_PRIORITIES:

        flash(
            "Invalid ticket priority.",
            "danger"
        )

        return redirect(
            url_for(
                "tickets.ticket_detail",
                ticket_id=ticket.id
            )
        )

    try:

        ticket.priority = new_priority

        db.session.commit()

        flash(
            "Ticket priority updated successfully!",
            "success"
        )

    except Exception:

        db.session.rollback()

        current_app.logger.exception(
            "Priority update failed"
        )

        flash(
            "Unable to update ticket priority.",
            "danger"
        )

    return redirect(
        url_for(
            "tickets.ticket_detail",
            ticket_id=ticket.id
        )
    )


# --------------------------------------------------
# 7. Admin/Assigned Agent:
#    Update ticket status and add work notes
# --------------------------------------------------

@tickets.route("/<int:ticket_id>/update", methods=["POST"])
@login_required
@role_required("admin", "agent")
def update_ticket(ticket_id):

    ticket = Ticket.query.get_or_404(ticket_id)

    # Agents cannot update tickets assigned to others
    if not agent_can_access(ticket):
        abort(403)

    # Get submitted form values
    new_status = request.form.get(
        "status", ""
    ).strip()

    work_note = request.form.get(
        "work_note", ""
    ).strip()

    # Validate status
    if new_status not in ALLOWED_STATUSES:

        flash(
            "Invalid ticket status.",
            "danger"
        )

        return redirect(
            url_for(
                "tickets.ticket_detail",
                ticket_id=ticket.id
            )
        )

    # Validate work note
    if not work_note:

        flash(
            "Please enter a work note.",
            "danger"
        )

        return redirect(
            url_for(
                "tickets.ticket_detail",
                ticket_id=ticket.id
            )
        )

    try:

        # Existing status update functionality
        ticket.status = new_status

        # Existing internal work-note functionality
        note = TicketWorkNote(
            note=work_note,
            ticket_id=ticket.id,
            user_id=current_user.id
        )

        db.session.add(note)

        db.session.commit()

        flash(
            "Ticket updated successfully!",
            "success"
        )

    except Exception:

        db.session.rollback()

        current_app.logger.exception(
            "Ticket update failed"
        )

        flash(
            "Unable to update the ticket.",
            "danger"
        )

    return redirect(
        url_for(
            "tickets.ticket_detail",
            ticket_id=ticket.id
        )
    )