"""Unit and HTTP API tests for employee registration."""

import json
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

from ems.db import init_db
from ems.repository import DuplicateEmployeeError, create_employee
from ems.server import create_server


class EmployeeRegistrationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmpdir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmpdir.name) / "test.db"
        init_db(self.db_path)
        self.server = create_server(host="127.0.0.1", port=0, db_path=self.db_path, quiet=True)
        self.port = self.server.server_address[1]
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self) -> None:
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)
        self.tmpdir.cleanup()

    def _post_employee(self, payload: dict) -> tuple[int, dict]:
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.port}/api/employees",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req) as resp:
                return resp.status, json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as err:
            with err:
                return err.code, json.loads(err.read().decode("utf-8"))

    def test_create_employee_auto_generates_code(self) -> None:
        emp = create_employee(
            self.db_path,
            {
                "full_name": "Priya Nair",
                "email": "priya.nair@company.com",
                "department": "Engineering",
                "role": "Software Engineer",
                "salary": 92000,
                "hire_date": "2026-02-10",
            },
        )
        self.assertEqual(emp["employee_code"], "EMP-1001")
        self.assertEqual(emp["status"], "Active")

    def test_post_employee_returns_201_and_persists(self) -> None:
        status, data = self._post_employee(
            {
                "full_name": "Marcus Reed",
                "email": "marcus.reed@company.com",
                "department": "Product",
                "role": "Product Manager",
                "salary": 105000,
                "hire_date": "2026-03-01",
                "status": "Active",
            }
        )
        self.assertEqual(status, 201)
        self.assertEqual(data["employee"]["full_name"], "Marcus Reed")
        self.assertTrue(data["employee"]["employee_code"].startswith("EMP-"))

    def test_duplicate_email_returns_409_conflict(self) -> None:
        payload = {
            "full_name": "Elena Vance",
            "email": "elena@company.com",
            "department": "Design",
            "role": "UX Designer",
            "salary": 88000,
            "hire_date": "2026-04-12",
        }
        status1, _ = self._post_employee(payload)
        status2, body2 = self._post_employee(payload)
        self.assertEqual(status1, 201)
        self.assertEqual(status2, 409)
        self.assertIn("email", body2["error"].lower())

        with self.assertRaises(DuplicateEmployeeError):
            create_employee(self.db_path, payload)

    def test_invalid_payload_returns_400(self) -> None:
        status, body = self._post_employee({"full_name": "", "email": "bad"})
        self.assertEqual(status, 400)
        self.assertIn("details", body)


if __name__ == "__main__":
    unittest.main()
