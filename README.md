# # IT Service Management System (ITSM)
A web-based IT Service Management application built using Python, Flask, PostgreSQL, SQLAlchemy, HTML, CSS, and Bootstrap.

## Features

- User registration and authentication
- Role-based access control (Admin, Agent, Employee)
- Role-specific dashboards
- Employee ticket creation and tracking
- Admin ticket assignment and reassignment
- Ticket priority management
- Ticket status management
- Internal work notes
- Agent-specific ticket access
- PostgreSQL database integration
- Database migrations using Flask-Migrate

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, Flask |
| Frontend | HTML, CSS, Bootstrap, JavaScript |
| Database | PostgreSQL (Neon) |
| ORM | Flask-SQLAlchemy |
| Authentication | Flask-Login |
| Forms and CSRF | Flask-WTF |
| Database migrations | Flask-Migrate |
| Version control | Git and GitHub |


## Prerequisites

- Python 3.10 or later
- Git
- PostgreSQL database (local PostgreSQL or Neon)
- VS Code or another code editor
  

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/IT-Service-Management.git
```

### 2. Navigate to the project directory

```bash
cd IT-Service-Management
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the virtual environment

Windows:

```bash
venv\Scripts\activate
```

macOS / Linux:

```bash
source venv/bin/activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure environment variables

Create a `.env` file in the project root.

Copy the contents of `.env.example` and provide your own values:

```env
SECRET_KEY=your-secret-key
DATABASE_URL=your-postgresql-connection-string
```

Do not share your actual database credentials or commit your `.env` file.

### 7. Run database migrations

```bash
flask --app run.py db upgrade
```

This creates or updates the database tables using the migration files included in the repository.

### 8. Create an administrator account

```bash
flask --app run.py create-admin
```

Follow the prompts to create your administrator account.

### 9. Start the application

```bash
python run.py
```

Open the following address in your browser:

http://127.0.0.1:5000

## User Roles

| Role | Permissions |
|---|---|
| Admin | View all tickets, assign agents, change priority and status, add work notes |
| Agent | View assigned tickets, update status, add work notes |
| Employee | Create tickets and view their own tickets |

# Development roadmap

1. Phase 1 – Project setup
   - Install Python and Flask.
   - Create the project structure.
   - Configure PostgreSQL.
   - Connect Flask to the database.
2. Phase 2 – Authentication
   - Registration page.
   - Login and logout.
   - Password hashing.
   - Admin, Employee and Agent roles.
3. Phase 3 – Ticket creation
   - Create tickets.
   - Generate ticket IDs.
   - Save tickets in PostgreSQL.
   - Display tickets.
4. Phase 4 – Ticket assignment
   - Assign tickets to agents.
   - Change ticket status.
   - Update priority.
   - Add comments.
5. Phase 5 – Dashboard
   - Admin dashboard.
   - Employee dashboard.
   - Support agent dashboard.
   - Charts and ticket statistics.
6. Phase 6 – Advanced functionality
   - SLA management.
   - Ticket history.
   - Email notifications.
   - Search and filtering.
7. Phase 7 – Deployment
   - Push code to GitHub.
   - Create Neon PostgreSQL database.
   - Deploy Flask application on Render.
   - Configure environment variables.
   - Test the live application.



# Project Structure

IT-Service-Management/
├── app/
│   ├── auth/
│   ├── dashboard/
│   ├── tickets/
│   ├── templates/
│   ├── __init__.py
│   ├── extensions.py
│   └── models.py
├── migrations/
├── config.py
├── run.py
├── requirements.txt
├── .env.example
└── README.md



















# Authentication flow

We'll use:

- Flask-Login for session management.
- Werkzeug for password hashing.
- Flask-WTF for secure forms and CSRF protection.
- SQLAlchemy for database operations.

# Understanding the authentication flow

When a user registers:

1. Flask receives the registration form.
2. Flask-WTF validates the fields.
3. We check whether the email already exists.
4. We create a User object.
5. We hash the password.
6. We save the user in PostgreSQL.

When a user logs in:

1. We find the user by email.
2. We verify the password.
3. login_user(user) creates the authenticated session.
4. The user is redirected to the dashboard.
   logout_user() terminates the authenticated session.



