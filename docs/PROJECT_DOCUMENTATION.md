# TaskFlow Project Documentation

## 1. Project Overview

TaskFlow is a Flask-based task management web application created for a college final-year project. The project solves a simple but practical problem: people need a secure and organized way to manage daily work, deadlines and progress.

The application matches the requested academic stack:

- Python 3.x
- Flask framework
- HTML5
- CSS3
- JavaScript
- SQLite database

## 2. Main Objectives

- Provide a secure multi-user login and registration system
- Allow users to create, read, update and delete tasks
- Allow users to mark tasks as completed or pending
- Keep each user's tasks private
- Deliver a responsive interface for mobile and laptop screens
- Prepare the codebase for deployment and GitHub submission

## 3. Functional Modules

### 3.1 Authentication Module

Responsibilities:

- Register new users
- Validate login requests
- Store passwords as hashes
- Maintain secure sessions
- Restrict access to authenticated-only pages

Files:

- `app/auth/routes.py`
- `app/core/auth.py`

### 3.2 Task Management Module

Responsibilities:

- Create tasks
- List tasks
- Edit tasks
- Delete tasks
- Search tasks
- Filter by status
- Sort by due date or recency

Files:

- `app/tasks/routes.py`
- `app/templates/tasks/index.html`
- `app/templates/tasks/edit.html`

### 3.3 Dashboard Module

Responsibilities:

- Show summary cards
- Show progress percentage
- Show upcoming tasks
- Show recent task activity

Files:

- `app/core/routes.py`
- `app/templates/dashboard.html`

### 3.4 Database Module

Responsibilities:

- Create tables automatically
- Persist users and tasks
- Enforce foreign key constraints
- Keep user-task relationships secure

Files:

- `app/core/db.py`

## 4. Architecture

The project uses a three-tier architecture.

### 4.1 Presentation Layer

Built with:

- HTML templates using Jinja
- CSS for layout, palette and responsiveness
- JavaScript for menu behavior, flash dismissal and delete confirmation

Files:

- `app/templates/`
- `app/static/css/styles.css`
- `app/static/js/app.js`

### 4.2 Application Layer

Built with:

- Flask application factory
- Blueprint-based route separation
- Session and CSRF protection helpers

Files:

- `app/__init__.py`
- `app/core/`
- `app/auth/`
- `app/tasks/`

### 4.3 Data Layer

Built with:

- SQLite
- `users` table
- `tasks` table

Files:

- `app/core/db.py`
- `data/taskflow.db` created at runtime

## 5. Database Design

### 5.1 Users Table

Fields:

- `id`
- `full_name`
- `email`
- `password_hash`
- `created_at`

### 5.2 Tasks Table

Fields:

- `id`
- `user_id`
- `title`
- `description`
- `due_date`
- `status`
- `created_at`
- `updated_at`

Relationship:

- One user can own many tasks
- Each task belongs to exactly one user

## 6. Security Design

The project includes practical security measures suitable for an academic full-stack application:

- Password hashing through Werkzeug
- Session-based login handling
- CSRF token validation on mutating forms
- Route protection with `login_required`
- Ownership checks before edit, delete or status update operations
- Safe redirect validation to avoid open redirects

## 7. UI and Responsive Design

The UI was designed to feel polished and modern while staying readable for project evaluation.

Design choices:

- Soft blue and teal base palette with amber highlights
- Strong spacing and card-based visual hierarchy
- Mobile navigation menu for small screens
- Flexible grids for dashboard, auth pages and task board
- Visual status pills for pending and completed tasks

Responsive behavior:

- Desktop uses multi-column layout
- Tablet collapses large sections into single columns where needed
- Mobile converts navigation and card grids into stacked layouts

## 8. Route Map

### Public Routes

- `/` landing page
- `/health` health check
- `/auth/register`
- `/auth/login`

### Protected Routes

- `/dashboard`
- `/tasks/`
- `/tasks/<id>/edit`
- `/tasks/<id>/status`
- `/tasks/<id>/delete`
- `/auth/logout`

## 9. Core Files Explained

### `app/__init__.py`

Creates the Flask app, loads configuration, initializes authentication and database logic, registers blueprints and defines error pages.

### `app/config.py`

Stores environment-driven configuration such as the secret key and database path.

### `app/core/db.py`

Initializes SQLite, defines schema creation logic and exposes helper functions for database operations.

### `app/core/auth.py`

Handles login session state, CSRF generation and validation, safe redirects and the `login_required` decorator.

### `app/auth/routes.py`

Contains registration, login and logout flows.

### `app/tasks/routes.py`

Contains the full task CRUD logic plus status tracking, filtering and ownership checks.

## 10. Deployment Readiness

The project is ready for deployment because it includes:

- `requirements.txt`
- `Procfile`
- `Dockerfile`
- `wsgi.py`
- Waitress production server entry point
- Environment-variable-based configuration

## 11. QA Strategy

The project includes automated QA coverage using Python `unittest`.

Covered behaviors:

- Registration, login and logout
- Protected-route access checks
- Task create, update, status toggle and delete
- User-to-user privacy isolation
- Invalid form handling

Test file:

- `tests/test_app.py`

## 12. Future Enhancements

The original project document suggested future scope. The codebase is structured so these can be added later:

- Email reminders
- Priority tags
- Calendar view
- Team collaboration
- Analytics and progress reports
- OTP or multi-factor authentication

## 13. Conclusion

TaskFlow now satisfies the original academic requirements while also improving the submission quality with better structure, responsive design, deployment packaging, QA coverage and documentation. It is suitable for demonstration, viva explanation, GitHub submission and further extension.
