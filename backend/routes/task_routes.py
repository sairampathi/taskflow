"""
task_routes.py
CRUD endpoints for tasks, scoped to the authenticated user.
"""

from flask import Blueprint, request, jsonify
from database import get_db_connection
from auth import token_required

task_bp = Blueprint("tasks", __name__)

VALID_STATUS = {"todo", "in_progress", "done"}
VALID_PRIORITY = {"low", "medium", "high"}


def row_to_dict(row):
    return dict(row)


@task_bp.route("/tasks", methods=["GET"])
@token_required
def get_tasks():
    status = request.args.get("status")
    priority = request.args.get("priority")

    query = "SELECT * FROM tasks WHERE user_id = ?"
    params = [request.user_id]

    if status:
        if status not in VALID_STATUS:
            return jsonify({"error": f"status must be one of {sorted(VALID_STATUS)}"}), 400
        query += " AND status = ?"
        params.append(status)

    if priority:
        if priority not in VALID_PRIORITY:
            return jsonify({"error": f"priority must be one of {sorted(VALID_PRIORITY)}"}), 400
        query += " AND priority = ?"
        params.append(priority)

    query += " ORDER BY due_date IS NULL, due_date ASC, created_at DESC"

    conn = get_db_connection()
    tasks = conn.execute(query, params).fetchall()
    conn.close()

    return jsonify({"tasks": [row_to_dict(t) for t in tasks], "count": len(tasks)}), 200


@task_bp.route("/tasks/<int:task_id>", methods=["GET"])
@token_required
def get_task(task_id):
    conn = get_db_connection()
    task = conn.execute(
        "SELECT * FROM tasks WHERE id = ? AND user_id = ?", (task_id, request.user_id)
    ).fetchone()
    conn.close()

    if not task:
        return jsonify({"error": "Task not found"}), 404
    return jsonify(row_to_dict(task)), 200


@task_bp.route("/tasks", methods=["POST"])
@token_required
def create_task():
    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "").strip()
    description = data.get("description", "")
    status = data.get("status", "todo")
    priority = data.get("priority", "medium")
    due_date = data.get("due_date")

    if not title:
        return jsonify({"error": "title is required"}), 400
    if status not in VALID_STATUS:
        return jsonify({"error": f"status must be one of {sorted(VALID_STATUS)}"}), 400
    if priority not in VALID_PRIORITY:
        return jsonify({"error": f"priority must be one of {sorted(VALID_PRIORITY)}"}), 400

    conn = get_db_connection()
    cursor = conn.execute(
        """INSERT INTO tasks (user_id, title, description, status, priority, due_date)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (request.user_id, title, description, status, priority, due_date),
    )
    conn.commit()
    task_id = cursor.lastrowid
    task = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    conn.close()

    return jsonify(row_to_dict(task)), 201


@task_bp.route("/tasks/<int:task_id>", methods=["PUT"])
@token_required
def update_task(task_id):
    conn = get_db_connection()
    task = conn.execute(
        "SELECT * FROM tasks WHERE id = ? AND user_id = ?", (task_id, request.user_id)
    ).fetchone()
    if not task:
        conn.close()
        return jsonify({"error": "Task not found"}), 404

    data = request.get_json(silent=True) or {}
    title = data.get("title", task["title"])
    description = data.get("description", task["description"])
    status = data.get("status", task["status"])
    priority = data.get("priority", task["priority"])
    due_date = data.get("due_date", task["due_date"])

    if status not in VALID_STATUS:
        conn.close()
        return jsonify({"error": f"status must be one of {sorted(VALID_STATUS)}"}), 400
    if priority not in VALID_PRIORITY:
        conn.close()
        return jsonify({"error": f"priority must be one of {sorted(VALID_PRIORITY)}"}), 400

    conn.execute(
        """UPDATE tasks SET title=?, description=?, status=?, priority=?, due_date=?,
           updated_at=CURRENT_TIMESTAMP WHERE id=? AND user_id=?""",
        (title, description, status, priority, due_date, task_id, request.user_id),
    )
    conn.commit()
    updated = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    conn.close()

    return jsonify(row_to_dict(updated)), 200


@task_bp.route("/tasks/<int:task_id>", methods=["DELETE"])
@token_required
def delete_task(task_id):
    conn = get_db_connection()
    task = conn.execute(
        "SELECT * FROM tasks WHERE id = ? AND user_id = ?", (task_id, request.user_id)
    ).fetchone()
    if not task:
        conn.close()
        return jsonify({"error": "Task not found"}), 404

    conn.execute("DELETE FROM tasks WHERE id = ? AND user_id = ?", (task_id, request.user_id))
    conn.commit()
    conn.close()
    return jsonify({"message": "Task deleted successfully"}), 200


@task_bp.route("/tasks/stats", methods=["GET"])
@token_required
def get_stats():
    conn = get_db_connection()
    rows = conn.execute(
        "SELECT status, COUNT(*) as count FROM tasks WHERE user_id = ? GROUP BY status",
        (request.user_id,),
    ).fetchall()
    conn.close()

    stats = {"todo": 0, "in_progress": 0, "done": 0}
    for row in rows:
        stats[row["status"]] = row["count"]
    stats["total"] = sum(stats.values())

    return jsonify(stats), 200
