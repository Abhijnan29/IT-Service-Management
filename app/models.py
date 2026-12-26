from datetime import datetime, timezone

from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

from app.extensions import db


class User(UserMixin, db.Model):

    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(100), nullable=False)

    email = db.Column(
        db.String(120),
        unique=True,
        nullable=False,
        index=True
    )

    password_hash = db.Column(db.String(256), nullable=False)

    role = db.Column(
        db.String(20),
        nullable=False,
        default="employee"
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )

    # ADD THIS RELATIONSHIP
    tickets = db.relationship(
        "Ticket",
        back_populates="requester",
        lazy=True
    )

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f"<User {self.email}>"
    
class Ticket(db.Model):
    __tablename__ = "tickets"

    id = db.Column(db.Integer, primary_key=True)

    # Example: ITSM-1001
    ticket_number = db.Column(db.String(20), unique=True, nullable=True)

    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=False)

    category = db.Column(db.String(50), nullable=False)
    priority = db.Column(db.String(20), nullable=False, default="Medium")
    status = db.Column(db.String(30), nullable=False, default="Open")

    requester_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    requester = db.relationship(
        "User",
        back_populates="tickets"
    )
    
    
    work_notes = db.relationship(
    "TicketWorkNote",
    back_populates="ticket",
    cascade="all, delete-orphan",
    order_by="TicketWorkNote.created_at.desc()"
    )

    def __repr__(self):
        return f"<Ticket {self.ticket_number}>"


class TicketWorkNote(db.Model):
    __tablename__ = "ticket_work_notes"

    id = db.Column(db.Integer, primary_key=True)

    note = db.Column(db.Text, nullable=False)

    ticket_id = db.Column(
        db.Integer,
        db.ForeignKey("tickets.id"),
        nullable=False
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

    ticket = db.relationship(
        "Ticket",
        back_populates="work_notes"
    )

    author = db.relationship("User")