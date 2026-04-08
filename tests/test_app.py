from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True

PROJECT_ROOT = Path(__file__).resolve().parent.parent
TMP_ROOT = PROJECT_ROOT / ".tmp"
TMP_ROOT.mkdir(exist_ok=True)

from app import create_app  # noqa: E402
from app.core.db import fetch_one  # noqa: E402


class TaskFlowAppTestCase(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory(dir=TMP_ROOT)
        database_path = Path(self.temp_dir.name) / "test.db"

        self.app = create_app(
            {
                "TESTING": True,
                "SECRET_KEY": "test-secret-key",
                "DATABASE_PATH": database_path,
            }
        )
        self.client = self.app.test_client()

    def tearDown(self):
        self.temp_dir.cleanup()

    def post_with_csrf(self, url: str, data: dict, follow_redirects: bool = True):
        with self.client.session_transaction() as session:
            session["_csrf_token"] = "test-csrf-token"

        payload = {"csrf_token": "test-csrf-token", **data}
        return self.client.post(url, data=payload, follow_redirects=follow_redirects)

    def register_user(
        self,
        full_name: str = "Test User",
        email: str = "test@example.com",
        password: str = "strongpass123",
    ):
        return self.post_with_csrf(
            "/auth/register",
            {
                "full_name": full_name,
                "email": email,
                "password": password,
                "confirm_password": password,
            },
        )

    def login_user(self, email: str = "test@example.com", password: str = "strongpass123"):
        return self.post_with_csrf(
            "/auth/login",
            {
                "email": email,
                "password": password,
            },
        )

    def logout_user(self):
        return self.post_with_csrf("/auth/logout", {})

    def create_task(
        self,
        title: str = "Prepare report",
        description: str = "Finish the final project report.",
        due_date: str = "2026-04-12",
        status: str = "pending",
    ):
        return self.post_with_csrf(
            "/tasks/",
            {
                "title": title,
                "description": description,
                "due_date": due_date,
                "status": status,
                "redirect_to": "/tasks/",
            },
        )

    def test_registration_login_logout_and_dashboard_access(self):
        anonymous_response = self.client.get("/dashboard")
        self.assertEqual(anonymous_response.status_code, 302)
        self.assertIn("/auth/login", anonymous_response.location)

        register_response = self.register_user()
        self.assertEqual(register_response.status_code, 200)
        self.assertIn(b"Welcome to TaskFlow", register_response.data)
        self.assertIn(b"Quick add a task", register_response.data)

        logout_response = self.logout_user()
        self.assertEqual(logout_response.status_code, 200)
        self.assertIn(b"logged out successfully", logout_response.data)

        login_response = self.login_user()
        self.assertEqual(login_response.status_code, 200)
        self.assertIn(b"Welcome back", login_response.data)
        self.assertIn(b"Dashboard", login_response.data)

    def test_task_crud_and_status_workflow(self):
        self.register_user()

        create_response = self.create_task()
        self.assertEqual(create_response.status_code, 200)
        self.assertIn(b"Task created successfully", create_response.data)
        self.assertIn(b"Prepare report", create_response.data)

        with self.app.app_context():
            task = fetch_one("SELECT id, status, title FROM tasks WHERE title = ?", ("Prepare report",))
            self.assertIsNotNone(task)
            task_id = task["id"]
            self.assertEqual(task["status"], "pending")

        update_response = self.post_with_csrf(
            f"/tasks/{task_id}/edit",
            {
                "title": "Prepare updated report",
                "description": "Add deployment and testing screenshots.",
                "due_date": "2026-04-15",
                "status": "pending",
                "redirect_to": "/tasks/",
            },
        )
        self.assertEqual(update_response.status_code, 200)
        self.assertIn(b"Task updated successfully", update_response.data)
        self.assertIn(b"Prepare updated report", update_response.data)

        toggle_response = self.post_with_csrf(
            f"/tasks/{task_id}/status",
            {
                "status": "completed",
                "redirect_to": "/tasks/",
            },
        )
        self.assertEqual(toggle_response.status_code, 200)
        self.assertIn(b"Task status updated", toggle_response.data)

        with self.app.app_context():
            updated_task = fetch_one("SELECT status FROM tasks WHERE id = ?", (task_id,))
            self.assertEqual(updated_task["status"], "completed")

        delete_response = self.post_with_csrf(
            f"/tasks/{task_id}/delete",
            {
                "redirect_to": "/tasks/",
            },
        )
        self.assertEqual(delete_response.status_code, 200)
        self.assertIn(b"Task deleted successfully", delete_response.data)

        with self.app.app_context():
            deleted_task = fetch_one("SELECT id FROM tasks WHERE id = ?", (task_id,))
            self.assertIsNone(deleted_task)

    def test_task_privacy_between_users(self):
        self.register_user(full_name="User One", email="one@example.com")
        self.create_task(title="Private Task", description="Visible only to first user.")

        with self.app.app_context():
            task = fetch_one("SELECT id FROM tasks WHERE title = ?", ("Private Task",))
            self.assertIsNotNone(task)
            task_id = task["id"]

        self.logout_user()
        self.register_user(full_name="User Two", email="two@example.com")

        board_response = self.client.get("/tasks/")
        self.assertEqual(board_response.status_code, 200)
        self.assertNotIn(b"Private Task", board_response.data)

        edit_response = self.client.get(f"/tasks/{task_id}/edit")
        self.assertEqual(edit_response.status_code, 404)

        delete_response = self.post_with_csrf(
            f"/tasks/{task_id}/delete",
            {"redirect_to": "/tasks/"},
            follow_redirects=False,
        )
        self.assertEqual(delete_response.status_code, 404)

    def test_invalid_task_data_is_rejected(self):
        self.register_user()

        invalid_response = self.create_task(title="No", due_date="invalid-date")
        self.assertEqual(invalid_response.status_code, 400)
        self.assertIn(b"could not be saved", invalid_response.data)
        self.assertIn(b"Use a valid due date", invalid_response.data)


if __name__ == "__main__":
    unittest.main()
