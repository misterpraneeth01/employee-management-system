"""Unit and HTTP API tests for deleting employee records."""

import json
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

from ems.db import init_db
from ems.repository import create_employee, delete_employee, get_employee
from ems.server import create_server


class EmployeeDeleteTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmpdir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmpdir.name) / "test.db"
        init_db(self.db_path)
        self.emp = create_employee(
            self.db_path,
            {
                "full_name": "Noah Brooks",
                "email": "noah@company.com",
                "department": "Sales",
                "role": "Account Executive",
                "salary": 78000,
                "hire_date": "2026-03-05",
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

    def _delete_employee(self, emp_id: int) -> tuple[int, dict]:
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.port}/api/employees/{emp_id}",
            method="DELETE",
        )
        try:
            with urllib.request.urlopen(req) as resp:
                return resp.status, json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as err:
            with err:
                return err.code, json.loads(err.read().decode("utf-8"))

    def test_delete_employee_via_api(self) -> None:
        status, data = self._delete_employee(self.emp["id"])
        self.assertEqual(status, 200)
        self.assertEqual(data["deleted_id"], self.emp["id"])
        self.assertIsNone(get_employee(self.db_path, self.emp["id"]))

        status_again, _ = self._delete_employee(self.emp["id"])
        self.assertEqual(status_again, 404)

    def test_delete_missing_employee_returns_false(self) -> None:
        self.assertFalse(delete_employee(self.db_path, 9999))


if __name__ == "__main__":
    unittest.main()
