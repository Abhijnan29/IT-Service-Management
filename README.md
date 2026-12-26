# IT-Service-Management

Flask – Backend

Neon Free – PostgreSQL database

Bootstrap – Frontend

GitHub – Source code

Render – Application hosting

We'll support three roles:
Role Access
Admin Manage users, agents and all tickets
IT Support Agent View assigned tickets and resolve issues
Employee Create tickets and track their own tickets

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

Eg.

Admin
Email: admin@mail.com
Password: admin

Employee
Email: abhijnan2002@gmail.com
Password: Santa@2026
