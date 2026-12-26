from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SelectField, SubmitField
from wtforms.validators import DataRequired, Length


class TicketForm(FlaskForm):

    title = StringField(
        "Ticket Title",
        validators=[
            DataRequired(),
            Length(min=5, max=150)
        ]
    )

    description = TextAreaField(
        "Description",
        validators=[
            DataRequired(),
            Length(min=10)
        ]
    )

    category = SelectField(
        "Category",
        choices=[
            ("Hardware", "Hardware"),
            ("Software", "Software"),
            ("Network", "Network"),
            ("VPN", "VPN"),
            ("Email", "Email"),
            ("Access Management", "Access Management"),
            ("Other", "Other")
        ],
        validators=[DataRequired()]
    )

    priority = SelectField(
        "Priority",
        choices=[
            ("Low", "Low"),
            ("Medium", "Medium"),
            ("High", "High"),
            ("Critical", "Critical")
        ],
        validators=[DataRequired()]
    )

    submit = SubmitField("Submit Ticket")