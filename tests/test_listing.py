"""Unit and HTTP API tests for employee listing, filtering, and stats."""

import json
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

from ems.db import init_db
from ems.repository import create_employee, get_workforce_stats, list_employees
from ems.server import create_server


class EmployeeListingTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmpdir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmpdir.name) / "test.db"
        init_db(self.db_path)
        self.emp1 = create_employee(
            self.db_path,
            {
                "full_name": "Alice Johnson",
                "email": "alice@company.com",
                "department": "Engineering",
                "role": "Backend Engineer",
                "salary": 100000,
                "hire_date": "2026-01-10",
                "status": "Active",
            },
        )
        self.emp2 = create_employee(
            self.db_path,
            {
                "full_name": "David Kim",
                "email": "david@company.com",
                "department": "Design",
                "role": "Product Designer",
                "salary": 80000,
                "hire_date": "2026-02-15",
                "status": "On Leave",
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

    def _get(self, path: str) -> tuple[int, dict]:
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{self.port}{path}") as resp:
                return resp.status, json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as err:
            with err:
                return err.code, json.loads(err.read().decode("utf-8"))

    def test_list_and_filter_employees(self) -> None:
        all_emps = list_employees(self.db_path)
        self.assertEqual(len(all_emps), 2)

        eng_emps = list_employees(self.db_path, department="Engineering")
        self.assertEqual(len(eng_emps), 1)
        self.assertEqual(eng_emps[0]["full_name"], "Alice Johnson")

        search_emps = list_employees(self.db_path, search="david")
        self.assertEqual(len(search_emps), 1)
        self.assertEqual(search_emps[0]["email"], "david@company.com")

    def test_get_employees_api_with_query_params(self) -> None:
        status, data = self._get("/api/employees?status=On%20Leave")
        self.assertEqual(status, 200)
        self.assertEqual(len(data["employees"]), 1)
        self.assertEqual(data["employees"][0]["full_name"], "David Kim")

    def test_get_single_employee_and_404(self) -> None:
        status, data = self._get(f"/api/employees/{self.emp1['id']}")
        self.assertEqual(status, 200)
        self.assertEqual(data["employee"]["email"], "alice@company.com")

        status_missing, _ = self._get("/api/employees/9999")
        self.assertEqual(status_missing, 404)

    def test_workforce_stats(self) -> None:
        stats = get_workforce_stats(self.db_path)
        self.assertEqual(stats["total_employees"], 2)
        self.assertEqual(stats["active_employees"], 1)
        self.assertEqual(stats["departments_count"], 2)
        self.assertEqual(stats["average_salary"], 90000.0)


if __name__ == "__main__":
    unittest.main()
