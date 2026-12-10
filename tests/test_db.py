"""Unit tests for database initialization and payload validation."""

import tempfile
import unittest
from pathlib import Path

from ems.db import init_db, open_db
from ems.validators import ValidationError, validate_employee_payload


class DatabaseAndValidationTests(unittest.TestCase):
    def test_init_db_creates_employees_table(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = Path(tmpdir) / "test.db"
            init_db(db_path)
            with open_db(db_path) as conn:
                row = conn.execute(
                    "SELECT name FROM sqlite_master WHERE type='table' AND name='employees'"
                ).fetchone()
            self.assertIsNotNone(row)

    def test_validate_employee_payload_accepts_valid_data(self) -> None:
        cleaned = validate_employee_payload(
            {
                "full_name": "  Alice Johnson ",
                "email": "ALICE@Example.com",
                "department": "Engineering",
                "role": "Backend Engineer",
                "salary": "85000.5",
                "hire_date": "2026-01-15",
            }
        )
        self.assertEqual(cleaned["full_name"], "Alice Johnson")
        self.assertEqual(cleaned["email"], "alice@example.com")
        self.assertEqual(cleaned["salary"], 85000.5)
        self.assertEqual(cleaned["status"], "Active")

    def test_validate_employee_payload_rejects_invalid_fields(self) -> None:
        with self.assertRaises(ValidationError) as ctx:
            validate_employee_payload(
                {
                    "full_name": "",
                    "email": "invalid-email",
                    "department": "HR",
                    "role": "Specialist",
                    "salary": -100,
                    "hire_date": "15-01-2026",
                    "status": "Unknown",
                }
            )
        self.assertIn("full_name", ctx.exception.errors)
        self.assertIn("email", ctx.exception.errors)
        self.assertIn("salary", ctx.exception.errors)
        self.assertIn("hire_date", ctx.exception.errors)
        self.assertIn("status", ctx.exception.errors)


if __name__ == "__main__":
    unittest.main()
