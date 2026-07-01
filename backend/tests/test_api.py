"""
test_api.py
Automated tests for the TaskFlow API using Flask's built-in test client
and a temporary SQLite database (never touches taskflow.db).

Uses only Python's standard library (unittest) — no extra install needed.

Run with:  python -m unittest tests.test_api -v   (from the backend/ directory)
"""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import database
from app import create_app


class TaskFlowTestCase(unittest.TestCase):
    def setUp(self):
        self.db_fd, self.db_path = tempfile.mkstemp()
        database.DB_PATH = self.db_path
        database.init_db()

        app = create_app()
        app.config["TESTING"] = True
        self.client = app.test_client()

    def tearDown(self):
        os.close(self.db_fd)
        os.unlink(self.db_path)

    # ---- helpers ----
    def register(self, email="test@example.com", password="secret1"):
        return self.client.post(
            "/api/auth/register",
            json={"name": "Test User", "email": email, "password": password},
        )

    def auth_header(self, token):
        return {"Authorization": f"Bearer {token}"}

    # ---- tests ----
    def test_health_check(self):
        res = self.client.get("/api/health")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.get_json()["status"], "ok")

    def test_register_success(self):
        res = self.register()
        self.assertEqual(res.status_code, 201)
        body = res.get_json()
        self.assertIn("token", body)
        self.assertEqual(body["user"]["email"], "test@example.com")

    def test_register_duplicate_email_rejected(self):
        self.register()
        res = self.register()
        self.assertEqual(res.status_code, 409)

    def test_register_short_password_rejected(self):
        res = self.client.post(
            "/api/auth/register",
            json={"name": "Test", "email": "a@a.com", "password": "123"},
        )
        self.assertEqual(res.status_code, 400)

    def test_login_success(self):
        self.register()
        res = self.client.post(
            "/api/auth/login", json={"email": "test@example.com", "password": "secret1"}
        )
        self.assertEqual(res.status_code, 200)
        self.assertIn("token", res.get_json())

    def test_login_wrong_password(self):
        self.register()
        res = self.client.post(
            "/api/auth/login", json={"email": "test@example.com", "password": "wrong"}
        )
        self.assertEqual(res.status_code, 401)

    def test_tasks_require_auth(self):
        res = self.client.get("/api/tasks")
        self.assertEqual(res.status_code, 401)

    def test_create_and_list_task(self):
        token = self.register().get_json()["token"]
        res = self.client.post(
            "/api/tasks",
            json={"title": "Write tests", "priority": "high"},
            headers=self.auth_header(token),
        )
        self.assertEqual(res.status_code, 201)
        self.assertEqual(res.get_json()["title"], "Write tests")

        res = self.client.get("/api/tasks", headers=self.auth_header(token))
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.get_json()["count"], 1)

    def test_update_task(self):
        token = self.register().get_json()["token"]
        task = self.client.post(
            "/api/tasks", json={"title": "Old title"}, headers=self.auth_header(token)
        ).get_json()

        res = self.client.put(
            f"/api/tasks/{task['id']}",
            json={"title": "New title", "status": "done"},
            headers=self.auth_header(token),
        )
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.get_json()["title"], "New title")
        self.assertEqual(res.get_json()["status"], "done")

    def test_delete_task(self):
        token = self.register().get_json()["token"]
        task = self.client.post(
            "/api/tasks", json={"title": "To delete"}, headers=self.auth_header(token)
        ).get_json()

        res = self.client.delete(f"/api/tasks/{task['id']}", headers=self.auth_header(token))
        self.assertEqual(res.status_code, 200)

        res = self.client.get(f"/api/tasks/{task['id']}", headers=self.auth_header(token))
        self.assertEqual(res.status_code, 404)

    def test_users_cannot_see_each_others_tasks(self):
        token_a = self.register("a@example.com").get_json()["token"]
        token_b = self.register("b@example.com").get_json()["token"]

        self.client.post(
            "/api/tasks", json={"title": "A's task"}, headers=self.auth_header(token_a)
        )

        res = self.client.get("/api/tasks", headers=self.auth_header(token_b))
        self.assertEqual(res.get_json()["count"], 0)

    def test_stats_endpoint(self):
        token = self.register().get_json()["token"]
        self.client.post(
            "/api/tasks", json={"title": "T1", "status": "todo"}, headers=self.auth_header(token)
        )
        self.client.post(
            "/api/tasks", json={"title": "T2", "status": "done"}, headers=self.auth_header(token)
        )

        res = self.client.get("/api/tasks/stats", headers=self.auth_header(token))
        stats = res.get_json()
        self.assertEqual(stats["total"], 2)
        self.assertEqual(stats["todo"], 1)
        self.assertEqual(stats["done"], 1)


if __name__ == "__main__":
    unittest.main()
