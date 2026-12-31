import os
import datetime
from functools import wraps
import jwt
import psycopg2
from dotenv import load_dotenv
from flask import Flask, request, send_from_directory
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
from database import get_connection, get_cursor, init_db
load_dotenv()

JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")
if not JWT_SECRET_KEY:
    raise RuntimeError("JWT_SECRET_KEY is not configured")
app = Flask(__name__, static_folder="frontend", static_url_path="")
CORS(app)
# Create the PostgreSQL tables if they do not already exist.
init_db()
def token_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        auth_header = request.headers.get("Authorization")
        if not auth_header:
            return {"error": "Authorization header is missing"}, 401
        parts = auth_header.split()
        if len(parts) != 2 or parts[0] != "Bearer":
            return {"error": "Invalid authorization header"}, 401
        token = parts[1]
        try:
            payload = jwt.decode(
                token,
                JWT_SECRET_KEY,
                algorithms=["HS256"]
            )
        except jwt.ExpiredSignatureError:
            return {"error": "Token has expired"}, 401
        except jwt.InvalidTokenError:
            return {"error": "Invalid token"}, 401
        user_id = payload.get("user_id")
        if user_id is None:
            return {"error": "Invalid token payload"}, 401
        return func(user_id, *args, **kwargs)
    return wrapper

def get_task_title(data):
    if not data:
        return None
    # Supports both frontend formats:
    # {"task": "Learn Python"}
    # {"title": "Learn Python"}
    if "task" in data:
        return data["task"]
    if "title" in data:
        return data["title"]
    return None

def validate_task(data):
    task = get_task_title(data)
    if task is None:
        return None, {"error": "Please provide a task or title field"}, 400
    if not isinstance(task, str):
        return None, {"error": "Task must be a string"}, 400
    task = task.strip()
    if not task:
        return None, {"error": "Task cannot be empty"}, 400
    if len(task) > 100:
        return None, {"error": "Task title cannot exceed 100 characters"}, 400
    return task, None, None

@app.route("/")
def home():
    return send_from_directory(app.static_folder, "index.html")

@app.route("/about")
def about():
    return "TaskFlow - Flask Task Management Application"


@app.route("/tasks", methods=["GET"])
@token_required
def get_tasks(user_id):

    connection = get_connection()

    try:
        cursor = get_cursor(connection)

        cursor.execute(
            """
            SELECT id, title, completed, user_id
            FROM tasks
            WHERE user_id = %s
            ORDER BY id
            """,
            (user_id,)
        )

        rows = cursor.fetchall()

        return [dict(row) for row in rows], 200

    except psycopg2.Error:
        return {"error": "Unable to fetch tasks"}, 500

    finally:
        connection.close()


@app.route("/tasks", methods=["POST"])
@token_required
def create_task(user_id):

    data = request.get_json(silent=True)

    task, error, status = validate_task(data)

    if error:
        return error, status

    connection = get_connection()

    try:
        cursor = get_cursor(connection)

        cursor.execute(
            """
            INSERT INTO tasks (title, completed, user_id)
            VALUES (%s, %s, %s)
            RETURNING id
            """,
            (task, False, user_id)
        )

        task_id = cursor.fetchone()["id"]

        connection.commit()

        return {
            "message": "Task added successfully",
            "id": task_id,
            "task": task
        }, 201

    except psycopg2.Error:
        connection.rollback()
        return {"error": "Unable to create task"}, 500

    finally:
        connection.close()


@app.route("/tasks/<int:task_id>", methods=["PUT"])
@token_required
def update_task(user_id, task_id):

    data = request.get_json(silent=True)

    task, error, status = validate_task(data)

    if error:
        return error, status

    connection = get_connection()

    try:
        cursor = get_cursor(connection)

        cursor.execute(
            """
            UPDATE tasks
            SET title = %s
            WHERE id = %s AND user_id = %s
            """,
            (task, task_id, user_id)
        )

        if cursor.rowcount == 0:
            return {"error": "Task not found"}, 404

        connection.commit()

        return {
            "message": "Task updated successfully",
            "id": task_id,
            "task": task
        }, 200

    except psycopg2.Error:
        connection.rollback()
        return {"error": "Unable to update task"}, 500

    finally:
        connection.close()


@app.route("/tasks/<int:task_id>", methods=["DELETE"])
@token_required
def delete_task(user_id, task_id):

    connection = get_connection()

    try:
        cursor = get_cursor(connection)

        cursor.execute(
            """
            DELETE FROM tasks
            WHERE id = %s AND user_id = %s
            """,
            (task_id, user_id)
        )

        if cursor.rowcount == 0:
            return {"error": "Task not found"}, 404

        connection.commit()

        return {
            "message": "Task deleted successfully",
            "id": task_id
        }, 200

    except psycopg2.Error:
        connection.rollback()
        return {"error": "Unable to delete task"}, 500

    finally:
        connection.close()


@app.route("/register", methods=["POST"])
def register():

    data = request.get_json(silent=True)

    if not data or not all(
        field in data for field in ["name", "email", "password"]
    ):
        return {
            "error": "Name, email and password are required"
        }, 400

    name = data["name"]
    email = data["email"]
    password = data["password"]

    if not isinstance(name, str):
        return {"error": "Name must be a string"}, 400

    if not isinstance(email, str):
        return {"error": "Email must be a string"}, 400

    if not isinstance(password, str):
        return {"error": "Password must be a string"}, 400

    name = name.strip()
    email = email.strip()

    if not name:
        return {"error": "Name cannot be empty"}, 400

    if not email:
        return {"error": "Email cannot be empty"}, 400

    if not password.strip():
        return {"error": "Password cannot be empty"}, 400

    password_hash = generate_password_hash(password)

    connection = get_connection()

    try:
        cursor = get_cursor(connection)

        cursor.execute(
            "SELECT id FROM users WHERE email = %s",
            (email,)
        )

        existing_user = cursor.fetchone()

        if existing_user:
            return {"error": "Email already registered"}, 409

        cursor.execute(
            """
            INSERT INTO users (name, email, password_hash)
            VALUES (%s, %s, %s)
            """,
            (name, email, password_hash)
        )

        connection.commit()

        return {
            "message": "User registered successfully"
        }, 201

    except psycopg2.Error as error:

        connection.rollback()

        if error.pgcode == "23505":
            return {"error": "Email already registered"}, 409

        return {"error": "Unable to register user"}, 500

    finally:
        connection.close()


@app.route("/login", methods=["POST"])
def login():

    data = request.get_json(silent=True)

    if not data or "email" not in data or "password" not in data:
        return {"error": "Email and password are required"}, 400

    email = data["email"]
    password = data["password"]

    if not isinstance(email, str):
        return {"error": "Email must be a string"}, 400

    if not isinstance(password, str):
        return {"error": "Password must be a string"}, 400

    email = email.strip()

    if not email:
        return {"error": "Email cannot be empty"}, 400

    if not password.strip():
        return {"error": "Password cannot be empty"}, 400

    connection = get_connection()

    try:
        cursor = get_cursor(connection)

        cursor.execute(
            """
            SELECT id, password_hash
            FROM users
            WHERE email = %s
            """,
            (email,)
        )

        user = cursor.fetchone()

        if user is None:
            return {"error": "Invalid credentials"}, 401

        if not check_password_hash(user["password_hash"], password):
            return {"error": "Invalid credentials"}, 401

        payload = {
            "user_id": user["id"],
            "exp": datetime.datetime.now(datetime.timezone.utc)
            + datetime.timedelta(hours=1)
        }

        token = jwt.encode(
            payload,
            JWT_SECRET_KEY,
            algorithm="HS256"
        )

        return {
            "message": "Login successful",
            "token": token
        }, 200

    except psycopg2.Error:
        return {"error": "Unable to login"}, 500

    finally:
        connection.close()
if __name__ == "__main__":
    app.run(debug=False)
