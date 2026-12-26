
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
from app.models import Ticket, TicketWorkNote
from app.tickets.forms import TicketForm
from app.auth.decorators import role_required


tickets = Blueprint("tickets", __name__, url_prefix="/tickets")


# --------------------------------------------------
# 1. Display tickets created by the logged-in employee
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
# 2. Create a new ticket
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

    return render_template(
        "tickets/detail.html",
        ticket=ticket
    )


# --------------------------------------------------
# 4. Admin/Agent: Display all employee tickets
# --------------------------------------------------

@tickets.route("/manage")
@login_required
@role_required("admin", "agent")
def manage_tickets():

    try:

        # Fetch all tickets from database
        all_tickets = (
            Ticket.query
            .order_by(Ticket.created_at.desc())
            .all()
        )

        # Log total ticket count
        current_app.logger.info(
            "Total tickets found: %s",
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
# 5. Admin/Agent: Update ticket status and add work notes
# --------------------------------------------------

@tickets.route("/<int:ticket_id>/update", methods=["POST"])
@login_required
@role_required("admin", "agent")
def update_ticket(ticket_id):

    ticket = Ticket.query.get_or_404(ticket_id)

    # Get submitted form values
    new_status = request.form.get(
        "status", ""
    ).strip()

    work_note = request.form.get(
        "work_note", ""
    ).strip()

    # Allowed ticket statuses
    allowed_statuses = [
        "Open",
        "Assigned",
        "In Progress",
        "Resolved",
        "Closed"
    ]

    # Validate status
    if new_status not in allowed_statuses:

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

        # Update ticket status
        ticket.status = new_status

        # Create internal work note
        note = TicketWorkNote(
            note=work_note,
            ticket_id=ticket.id,
            user_id=current_user.id
        )

        db.session.add(note)

        # Save changes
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
