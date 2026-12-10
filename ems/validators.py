"""Validation helpers for Employee Management System payloads."""

from __future__ import annotations

import re
from datetime import datetime
from typing import Any

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
VALID_STATUSES = ("Active", "On Leave", "Inactive")
REQUIRED_FIELDS = ("full_name", "email", "department", "role", "salary", "hire_date")


class ValidationError(ValueError):
    """Raised when employee input data fails validation."""

    def __init__(self, errors: dict[str, str]) -> None:
        self.errors = errors
        message = "; ".join(f"{field}: {msg}" for field, msg in errors.items())
        super().__init__(message)


def validate_employee_payload(
    payload: dict[str, Any], *, partial: bool = False
) -> dict[str, Any]:
    """Validate and normalize an employee payload for creation or update."""
    if not isinstance(payload, dict):
        raise ValidationError({"payload": "Request body must be a JSON object."})

    errors: dict[str, str] = {}
    cleaned: dict[str, Any] = {}

    if not partial:
        for field in REQUIRED_FIELDS:
            val = payload.get(field)
            if val is None or (isinstance(val, str) and not val.strip()):
                errors[field] = "This field is required."

    for text_field in ("employee_code", "full_name", "department", "role"):
        if text_field in payload and payload[text_field] is not None:
            value = str(payload[text_field]).strip()
            if not value and text_field != "employee_code":
                errors[text_field] = "Must not be empty."
            elif value:
                cleaned[text_field] = value

    if "email" in payload and payload["email"] is not None:
        email = str(payload["email"]).strip().lower()
        if not EMAIL_RE.match(email):
            errors["email"] = "Must be a valid email address."
        else:
            cleaned["email"] = email

    if "salary" in payload and payload["salary"] is not None and payload["salary"] != "":
        try:
            salary = float(payload["salary"])
            if salary < 0:
                errors["salary"] = "Salary must be non-negative."
            else:
                cleaned["salary"] = round(salary, 2)
        except (TypeError, ValueError):
            errors["salary"] = "Salary must be a valid number."

    if "hire_date" in payload and payload["hire_date"] is not None and str(payload["hire_date"]).strip():
        hire_date = str(payload["hire_date"]).strip()
        try:
            datetime.strptime(hire_date, "%Y-%m-%d")
            cleaned["hire_date"] = hire_date
        except ValueError:
            errors["hire_date"] = "Hire date must use YYYY-MM-DD format."

    if "status" in payload and payload["status"] is not None and str(payload["status"]).strip():
        status = str(payload["status"]).strip()
        if status not in VALID_STATUSES:
            errors["status"] = f"Status must be one of: {', '.join(VALID_STATUSES)}."
        else:
            cleaned["status"] = status
    elif not partial:
        cleaned["status"] = "Active"

    if errors:
        raise ValidationError(errors)

    return cleaned
