
# from flask import Flask
# from config import Config
# from sqlalchemy import text

# from app.extensions import (
#     db,
#     migrate,
#     login_manager,
#     csrf
# )


# def create_app():

#     # 1. Create Flask application
#     app = Flask(__name__)

#     # 2. Load configuration
#     app.config.from_object(Config)

#     # 3. Initialize extensions
#     db.init_app(app)
#     migrate.init_app(app, db)
#     login_manager.init_app(app)
#     csrf.init_app(app)

#     # 4. Login configuration
#     login_manager.login_view = "auth.login"

#     # 5. Home route
#     @app.route("/")
#     def home():
#         return "IT Service Management System"

#     # 6. Health check route
#     @app.route("/health")
#     def health():
#         return {
#             "status": "success",
#             "message": "Application is running"
#         }

#     # 7. Database connection test
#     @app.route("/db-check")
#     def db_check():

#         try:
#             result = db.session.execute(
#                 text("SELECT 1")
#             )

#             value = result.scalar()

#             return {
#                 "status": "success",
#                 "database": "PostgreSQL",
#                 "connection": "Connected",
#                 "test_result": value
#             }

#         except Exception:

#             app.logger.exception(
#                 "Database connection failed"
#             )

#             return {
#                 "status": "error",
#                 "message": "Database connection failed"
#             }, 500

#     # 8. Return Flask application
#     return app



from flask import Flask
from config import Config
from sqlalchemy import text
import click
from flask import Blueprint, render_template, redirect, url_for, flash, current_app
from app.tickets.routes import tickets

from app.extensions import (
    db,
    migrate,
    login_manager,
    csrf
)


def create_app():

    # 1. Create Flask application
    app = Flask(__name__)

    # 2. Load configuration
    app.config.from_object(Config)

    # 3. Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    csrf.init_app(app)

    # 4. Login configuration
    login_manager.login_view = "auth.login"

    # 5. Import models
    from app.models import User, Ticket

    # 6. Import blueprints
    from app.auth.routes import auth
    from app.dashboard.routes import dashboard
    from app.tickets.routes import tickets

    # 7. Register blueprints
    app.register_blueprint(auth)
    app.register_blueprint(dashboard)
    app.register_blueprint(tickets)

    # 8. Load logged-in user
    @login_manager.user_loader
    def load_user(user_id):

        try:
            return db.session.get(User, int(user_id))

        except (ValueError, TypeError):
            return None

    # 9. Create Admin CLI command
    @app.cli.command("create-admin")
    def create_admin():

        name = click.prompt("Enter admin name")

        email = click.prompt(
            "Enter admin email"
        ).strip().lower()

        password = click.prompt(
            "Enter admin password",
            hide_input=True,
            confirmation_prompt=True
        )

        existing_user = User.query.filter_by(
            email=email
        ).first()

        if existing_user:

            click.echo("User already exists.")
            return

        admin = User(
            name=name,
            email=email,
            role="admin"
        )

        admin.set_password(password)

        db.session.add(admin)
        db.session.commit()

        click.echo("Admin account created successfully!")

    # 10. Home route
    @app.route("/")
    def home():

        return "IT Service Management System"

    # 11. Health check
    @app.route("/health")
    def health():

        return {
            "status": "success",
            "message": "Application is running"
        }

    # 12. Database connection check
    @app.route("/db-check")
    def db_check():

        try:

            result = db.session.execute(
                text("SELECT 1")
            )

            value = result.scalar()

            return {
                "status": "success",
                "database": "PostgreSQL",
                "connection": "Connected",
                "test_result": value
            }

        except Exception:

            app.logger.exception(
                "Database connection failed"
            )

            return {
                "status": "error",
                "message": "Database connection failed"
            }, 500

    # 13. Return application
    return app
