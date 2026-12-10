"""Unit and HTTP API tests for updating employee records."""

import json
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

from ems.db import init_db
from ems.repository import create_employee, update_employee
from ems.server import create_server


class EmployeeUpdateTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmpdir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmpdir.name) / "test.db"
        init_db(self.db_path)
        self.emp1 = create_employee(
            self.db_path,
            {
                "full_name": "Sara Patel",
                "email": "sara@company.com",
                "department": "Engineering",
                "role": "Junior Developer",
                "salary": 75000,
                "hire_date": "2026-01-20",
            },
        )
        self.emp2 = create_employee(
            self.db_path,
            {
                "full_name": "Liam Chen",
                "email": "liam@company.com",
                "department": "Finance",
                "role": "Financial Analyst",
                "salary": 82000,
                "hire_date": "2026-02-01",
            },
        )
        self.server = create_server(host="127.0.0.1", port=0, db_path=self.db_path, quiet=True)
        self.port = self.server.server_address[1]
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self) -> None:
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)
        self.tmpdir.cleanup()

    def _put_employee(self, emp_id: int, payload: dict) -> tuple[int, dict]:
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.port}/api/employees/{emp_id}",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="PUT",
        )
        try:
            with urllib.request.urlopen(req) as resp:
                return resp.status, json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as err:
            with err:
                return err.code, json.loads(err.read().decode("utf-8"))

    def test_update_employee_details(self) -> None:
        status, data = self._put_employee(
            self.emp1["id"],
            {"role": "Senior Developer", "salary": 112000, "status": "On Leave"},
        )
        self.assertEqual(status, 200)
        self.assertEqual(data["employee"]["role"], "Senior Developer")
        self.assertEqual(data["employee"]["salary"], 112000.0)
        self.assertEqual(data["employee"]["status"], "On Leave")

    def test_update_missing_employee_returns_404(self) -> None:
        status, _ = self._put_employee(9999, {"role": "Director"})
        self.assertEqual(status, 404)
        self.assertIsNone(update_employee(self.db_path, 9999, {"role": "Director"}))

    def test_update_duplicate_email_returns_409(self) -> None:
        status, body = self._put_employee(self.emp1["id"], {"email": "liam@company.com"})
        self.assertEqual(status, 409)
        self.assertIn("email", body["error"].lower())

    def test_update_invalid_salary_returns_400(self) -> None:
        status, body = self._put_employee(self.emp1["id"], {"salary": -500})
        self.assertEqual(status, 400)
        self.assertIn("details", body)


if __name__ == "__main__":
    unittest.main()
