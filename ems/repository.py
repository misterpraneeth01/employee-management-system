"""Database repository operations for employee records."""

from __future__ import annotations

import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from ems.db import open_db
from ems.validators import validate_employee_payload


class DuplicateEmployeeError(ValueError):
    """Raised when an employee email or code already exists."""


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def _generate_employee_code(conn: sqlite3.Connection) -> str:
    row = conn.execute("SELECT COALESCE(MAX(id), 0) + 1001 AS next_num FROM employees").fetchone()
    next_num = int(row["next_num"]) if row else 1001
    return f"EMP-{next_num}"


def _row_to_dict(row: sqlite3.Row) -> dict[str, Any]:
    return dict(row)


def create_employee(db_path: str | Path, payload: dict[str, Any]) -> dict[str, Any]:
    """Validate and insert a new employee record, returning the saved record."""
    cleaned = validate_employee_payload(payload, partial=False)
    now = _utc_now_iso()

    with open_db(db_path) as conn:
        employee_code = cleaned.get("employee_code") or _generate_employee_code(conn)
        try:
            cursor = conn.execute(
                """
                INSERT INTO employees (
                    employee_code, full_name, email, department,
                    role, salary, hire_date, status, created_at, updated_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    employee_code,
                    cleaned["full_name"],
                    cleaned["email"],
                    cleaned["department"],
                    cleaned["role"],
                    cleaned["salary"],
                    cleaned["hire_date"],
                    cleaned["status"],
                    now,
                    now,
                ),
            )
        except sqlite3.IntegrityError as exc:
            msg = str(exc).lower()
            if "email" in msg:
                raise DuplicateEmployeeError("An employee with this email already exists.") from exc
            if "employee_code" in msg:
                raise DuplicateEmployeeError("An employee with this employee code already exists.") from exc
            raise DuplicateEmployeeError("Duplicate employee record.") from exc

        row = conn.execute(
            "SELECT * FROM employees WHERE id = ?", (cursor.lastrowid,)
        ).fetchone()
        return _row_to_dict(row)
