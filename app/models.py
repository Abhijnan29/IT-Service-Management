
from datetime import datetime, timezone

from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

from app.extensions import db


# ==================================================
# USER MODEL
# ==================================================

class User(UserMixin, db.Model):

    __tablename__ = "users"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    name = db.Column(
        db.String(100),
        nullable=False
    )

    email = db.Column(
        db.String(120),
        unique=True,
        nullable=False,
        index=True
    )

    password_hash = db.Column(
        db.String(256),
        nullable=False
    )

    role = db.Column(
        db.String(20),
        nullable=False,
        default="employee",
        index=True
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )

    # Tickets created by this user
    tickets = db.relationship(
        "Ticket",
        back_populates="requester",
        foreign_keys="Ticket.requester_id",
        lazy=True
    )

    # Tickets assigned to this user
    assigned_tickets = db.relationship(
        "Ticket",
        back_populates="assigned_agent",
        foreign_keys="Ticket.assigned_to_id",
        lazy=True
    )

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f"<User {self.email}>"


# ==================================================
# TICKET MODEL
# ==================================================

class Ticket(db.Model):

    __tablename__ = "tickets"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    ticket_number = db.Column(
        db.String(20),
        unique=True,
        nullable=True
    )

    title = db.Column(
        db.String(150),
        nullable=False
    )

    description = db.Column(
        db.Text,
        nullable=False
    )

    category = db.Column(
        db.String(50),
        nullable=False
    )

    priority = db.Column(
        db.String(20),
        nullable=False,
        default="Medium",
        index=True
    )

    status = db.Column(
        db.String(30),
        nullable=False,
        default="Open",
        index=True
    )

    # Employee who created the ticket
    requester_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    # Agent assigned to the ticket
    assigned_to_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=True,
        index=True
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    # Relationship with ticket requester
    requester = db.relationship(
        "User",
        back_populates="tickets",
        foreign_keys=[requester_id]
    )

    # Relationship with assigned agent
    assigned_agent = db.relationship(
        "User",
        back_populates="assigned_tickets",
        foreign_keys=[assigned_to_id]
    )

    # Relationship with internal work notes
    work_notes = db.relationship(
        "TicketWorkNote",
        back_populates="ticket",
        cascade="all, delete-orphan",
        order_by="TicketWorkNote.created_at.desc()"
    )

    def __repr__(self):
        return f"<Ticket {self.ticket_number}>"


# ==================================================
# TICKET WORK NOTE MODEL
# ==================================================

class TicketWorkNote(db.Model):

    __tablename__ = "ticket_work_notes"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    note = db.Column(
        db.Text,
        nullable=False
    )

    ticket_id = db.Column(
        db.Integer,
        db.ForeignKey("tickets.id"),
        nullable=False,
        index=True
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    # Relationship with ticket
    ticket = db.relationship(
        "Ticket",
        back_populates="work_notes"
    )

    # User who created the work note
    author = db.relationship(
        "User"
    )

    def __repr__(self):
        return f"<TicketWorkNote {self.id}>"