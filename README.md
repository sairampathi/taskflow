# TaskFlow – Task Management Application

TaskFlow is a full-stack task management application built with Flask, PostgreSQL, and JavaScript. It allows users to securely register, log in, and manage their personal tasks.

## Features

- User registration and login
- JWT-based authentication
- Secure password hashing
- Create, view, update, and delete tasks
- User-specific task access and data isolation
- PostgreSQL database integration
- Responsive frontend using HTML, CSS, and JavaScript

## Tech Stack

**Backend:** Python, Flask, Flask-CORS

**Frontend:** HTML, CSS, JavaScript

**Database:** PostgreSQL (Neon)

**Authentication:** JWT, Werkzeug password hashing

**Deployment:** Render, Gunicorn

## Project Structure

```text
TaskFlow/
├── frontend/
│   ├── css/
│   │   └── style.css
│   ├── js/
│   │   └── app.js
│   ├── index.html
│   ├── login.html
│   └── register.html
├── app.py
├── database.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation and Setup

1. Clone the repository:

```bash
git clone [YOUR_GITHUB_REPOSITORY_URL]
cd python-backend-practice
```

2. Create a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Configure environment variables in a `.env` file:

```env
JWT_SECRET_KEY=your_secure_secret
DATABASE_URL=your_neon_database_url
```

5. Start the application:

```bash
python app.py
```

## API Endpoints


| POST | `/register` | Register a user |
| POST | `/login` | Authenticate a user |
| GET | `/tasks` | Get user's tasks |
| POST | `/tasks` | Create a task |
| PUT | `/tasks/<id>` | Update a task |
| DELETE | `/tasks/<id>` | Delete a task |

Protected task endpoints require a valid JWT Bearer token.

## Live Demo

[Open TaskFlow](https://taskflow-4q6p.onrender.com/)

## Author

Sairam Pathi

GitHub: [https://github.com/sairampathi](https://github.com/sairampathi)


