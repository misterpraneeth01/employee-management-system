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


def list_employees(
    db_path: str | Path,
    *,
    search: str | None = None,
    department: str | None = None,
    status: str | None = None,
) -> list[dict[str, Any]]:
    """Return employees filtered by optional search query, department, and status."""
    clauses: list[str] = []
    params: list[Any] = []

    if search and search.strip():
        pattern = f"%{search.strip().lower()}%"
        clauses.append(
            "(LOWER(full_name) LIKE ? OR LOWER(email) LIKE ? OR LOWER(employee_code) LIKE ? OR LOWER(role) LIKE ?)"
        )
        params.extend([pattern, pattern, pattern, pattern])

    if department and department.strip():
        clauses.append("department = ?")
        params.append(department.strip())

    if status and status.strip():
        clauses.append("status = ?")
        params.append(status.strip())

    where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    query = f"SELECT * FROM employees {where_sql} ORDER BY id DESC"

    with open_db(db_path) as conn:
        rows = conn.execute(query, params).fetchall()
        return [_row_to_dict(row) for row in rows]


def get_employee(db_path: str | Path, employee_id: int) -> dict[str, Any] | None:
    """Return a single employee by primary key ID, or None if not found."""
    with open_db(db_path) as conn:
        row = conn.execute(
            "SELECT * FROM employees WHERE id = ?", (employee_id,)
        ).fetchone()
        return _row_to_dict(row) if row else None


def get_workforce_stats(db_path: str | Path) -> dict[str, Any]:
    """Compute aggregate employee counts and average salary."""
    with open_db(db_path) as conn:
        row = conn.execute(
            """
            SELECT
                COUNT(*) AS total_employees,
                SUM(CASE WHEN status = 'Active' THEN 1 ELSE 0 END) AS active_employees,
                COUNT(DISTINCT department) AS departments_count,
                COALESCE(ROUND(AVG(salary), 2), 0.0) AS average_salary
            FROM employees
            """
        ).fetchone()
        return {
            "total_employees": int(row["total_employees"] or 0),
            "active_employees": int(row["active_employees"] or 0),
            "departments_count": int(row["departments_count"] or 0),
            "average_salary": float(row["average_salary"] or 0.0),
        }


def update_employee(
    db_path: str | Path, employee_id: int, payload: dict[str, Any]
) -> dict[str, Any] | None:
    """Update an existing employee record and return the updated row, or None if missing."""
    cleaned = validate_employee_payload(payload, partial=True)
    if not cleaned:
        return get_employee(db_path, employee_id)

    cleaned["updated_at"] = _utc_now_iso()
    assignments = ", ".join(f"{field} = ?" for field in cleaned)
    values = list(cleaned.values()) + [employee_id]

    with open_db(db_path) as conn:
        existing = conn.execute(
            "SELECT id FROM employees WHERE id = ?", (employee_id,)
        ).fetchone()
        if not existing:
            return None

        try:
            conn.execute(
                f"UPDATE employees SET {assignments} WHERE id = ?",
                values,
            )
        except sqlite3.IntegrityError as exc:
            msg = str(exc).lower()
            if "email" in msg:
                raise DuplicateEmployeeError("An employee with this email already exists.") from exc
            if "employee_code" in msg:
                raise DuplicateEmployeeError("An employee with this employee code already exists.") from exc
            raise DuplicateEmployeeError("Duplicate employee record.") from exc

        row = conn.execute(
            "SELECT * FROM employees WHERE id = ?", (employee_id,)
        ).fetchone()
        return _row_to_dict(row)


def delete_employee(db_path: str | Path, employee_id: int) -> bool:
    """Delete an employee record by ID, returning True if a row was removed."""
    with open_db(db_path) as conn:
        cursor = conn.execute("DELETE FROM employees WHERE id = ?", (employee_id,))
        return cursor.rowcount > 0
