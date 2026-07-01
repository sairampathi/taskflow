# TaskFlow — Task Management System

A full-stack task management web app with user authentication, a REST API backend, and a kanban-style dashboard. Built to demonstrate backend API design, database modeling, JWT authentication, and vanilla frontend development.

## Features

- **User authentication** — registration and login with hashed passwords (Werkzeug) and JWT-based session tokens
- **Task CRUD** — create, read, update, and delete tasks, scoped per-user
- **Kanban dashboard** — tasks grouped into To Do / In Progress / Done columns
- **Filtering** — filter tasks by status or priority via query params
- **Stats endpoint** — live counts of tasks by status for the dashboard summary cards
- **Automated tests** — 12 test cases covering auth, CRUD, authorization, and edge cases

## Tech Stack

| Layer     | Technology                                  |
|-----------|----------------------------------------------|
| Backend   | Python, Flask, PyJWT, Werkzeug (password hashing) |
| Database  | SQLite (dev) — schema is portable to MySQL/PostgreSQL |
| Frontend  | HTML5, CSS3, vanilla JavaScript (no framework/build step) |
| Testing   | Python `unittest` + Flask test client        |

## Project Structure

```
taskflow/
├── backend/
│   ├── app.py                 # Flask app factory & entry point
│   ├── database.py            # DB connection + initialization
│   ├── auth.py                 # Password hashing + JWT helpers
│   ├── schema.sql             # Database schema
│   ├── requirements.txt
│   ├── routes/
│   │   ├── auth_routes.py     # /api/auth/register, /api/auth/login
│   │   └── task_routes.py     # /api/tasks CRUD + /api/tasks/stats
│   └── tests/
│       └── test_api.py        # Automated test suite (12 tests)
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── app.js
└── README.md
```

## Getting Started

### Prerequisites
- Python 3.9+

### Setup

```bash
git clone https://github.com/<your-username>/taskflow.git
cd taskflow/backend
pip install -r requirements.txt
python app.py
```

The app will be available at **http://127.0.0.1:5000** — the Flask server serves both the API and the frontend.

### Running Tests

```bash
cd backend
python -m unittest tests.test_api -v
```

## API Endpoints

| Method | Endpoint              | Description                        | Auth required |
|--------|------------------------|-------------------------------------|:---:|
| POST   | `/api/auth/register`  | Create a new user account          | No  |
| POST   | `/api/auth/login`     | Log in and receive a JWT token     | No  |
| GET    | `/api/tasks`           | List the current user's tasks (supports `?status=` and `?priority=` filters) | Yes |
| GET    | `/api/tasks/<id>`      | Get a single task                  | Yes |
| POST   | `/api/tasks`           | Create a task                      | Yes |
| PUT    | `/api/tasks/<id>`      | Update a task                      | Yes |
| DELETE | `/api/tasks/<id>`      | Delete a task                      | Yes |
| GET    | `/api/tasks/stats`     | Get task counts by status          | Yes |
| GET    | `/api/health`          | Health check                       | No  |

Authenticated requests require an `Authorization: Bearer <token>` header.

## Design Notes

- **Passwords** are never stored in plain text — hashed with Werkzeug's `generate_password_hash` (PBKDF2).
- **JWT tokens** expire after 24 hours and are validated on every protected route via a `@token_required` decorator.
- **Tasks are scoped per-user** at the database query level (`WHERE user_id = ?`), not just hidden in the UI — verified by an automated test (`test_users_cannot_see_each_others_tasks`).
- **SQL is parameterized** throughout to prevent SQL injection.
- The schema is intentionally simple to port from SQLite to MySQL/PostgreSQL: swap the connector, change `?` placeholders to `%s`, and adjust `AUTOINCREMENT` syntax.

## Possible Extensions

- Task due-date reminders (email/notification)
- Drag-and-drop between kanban columns
- Task sharing/assignment between users
- Pagination for large task lists

## Author

Sairam Pathi — [GitHub](https://github.com/sairampathi) · [LinkedIn](https://linkedin.com/in/sairam-pathi)
