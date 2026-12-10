"""HTTP server and static file delivery for the Employee Management System."""

from __future__ import annotations

import json
import mimetypes
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

from ems.db import DEFAULT_DB_PATH, init_db
from ems.repository import (
    DuplicateEmployeeError,
    create_employee,
    delete_employee,
    get_employee,
    get_workforce_stats,
    list_employees,
    update_employee,
)
from ems.validators import ValidationError

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"


class EMSRequestHandler(BaseHTTPRequestHandler):
    """HTTP request handler for static UI assets and JSON API endpoints."""

    db_path: Path = DEFAULT_DB_PATH

    def log_message(self, format: str, *args: Any) -> None:
        """Suppress noisy stdout logging during automated test runs."""
        if getattr(self.server, "quiet", False):
            return
        super().log_message(format, *args)

    def send_json(self, status: HTTPStatus | int, payload: Any) -> None:
        """Serialize payload as JSON and write the HTTP response."""
        body = json.dumps(payload).encode("utf-8")
        self.send_response(int(status))
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def read_json_body(self) -> dict[str, Any]:
        """Read and decode a JSON object from the request body."""
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0:
            return {}
        raw = self.rfile.read(length)
        data = json.loads(raw.decode("utf-8"))
        if not isinstance(data, dict):
            raise ValueError("JSON body must be an object.")
        return data

    def serve_static(self, rel_path: str) -> None:
        """Serve a static asset from the static directory."""
        clean = rel_path.lstrip("/") or "index.html"
        target = (STATIC_DIR / clean).resolve()
        if not str(target).startswith(str(STATIC_DIR.resolve())) or not target.is_file():
            self.send_json(HTTPStatus.NOT_FOUND, {"error": "Resource not found."})
            return

        content_type, _ = mimetypes.guess_type(str(target))
        data = target.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type or "application/octet-stream")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _parse_employee_id(self, path: str) -> int | None:
        prefix = "/api/employees/"
        if not path.startswith(prefix):
            return None
        raw_id = path[len(prefix) :].strip("/")
        if not raw_id.isdigit():
            return None
        return int(raw_id)

    def do_GET(self) -> None:
        """Handle GET requests for employee queries, stats, health checks, and static assets."""
        parsed = urlparse(self.path)
        if parsed.path == "/api/health":
            self.send_json(HTTPStatus.OK, {"status": "ok"})
            return
        if parsed.path == "/api/stats":
            stats = get_workforce_stats(self.db_path)
            self.send_json(HTTPStatus.OK, {"stats": stats})
            return
        if parsed.path == "/api/employees":
            params = parse_qs(parsed.query)
            employees = list_employees(
                self.db_path,
                search=params.get("search", [None])[0],
                department=params.get("department", [None])[0],
                status=params.get("status", [None])[0],
            )
            stats = get_workforce_stats(self.db_path)
            self.send_json(HTTPStatus.OK, {"employees": employees, "stats": stats})
            return
        if parsed.path.startswith("/api/employees/"):
            emp_id = self._parse_employee_id(parsed.path)
            if emp_id is None:
                self.send_json(HTTPStatus.BAD_REQUEST, {"error": "Invalid employee ID."})
                return
            employee = get_employee(self.db_path, emp_id)
            if not employee:
                self.send_json(HTTPStatus.NOT_FOUND, {"error": "Employee not found."})
                return
            self.send_json(HTTPStatus.OK, {"employee": employee})
            return
        if parsed.path.startswith("/api/"):
            self.send_json(HTTPStatus.NOT_FOUND, {"error": "API endpoint not found."})
            return
        self.serve_static(parsed.path)

    def do_POST(self) -> None:
        """Handle POST requests for creating employee records."""
        parsed = urlparse(self.path)
        if parsed.path != "/api/employees":
            self.send_json(HTTPStatus.NOT_FOUND, {"error": "API endpoint not found."})
            return

        try:
            payload = self.read_json_body()
            employee = create_employee(self.db_path, payload)
        except (ValueError, json.JSONDecodeError) as exc:
            if isinstance(exc, ValidationError):
                self.send_json(
                    HTTPStatus.BAD_REQUEST,
                    {"error": "Validation failed.", "details": exc.errors},
                )
            elif isinstance(exc, DuplicateEmployeeError):
                self.send_json(HTTPStatus.CONFLICT, {"error": str(exc)})
            else:
                self.send_json(HTTPStatus.BAD_REQUEST, {"error": "Invalid JSON request body."})
            return

        self.send_json(HTTPStatus.CREATED, {"employee": employee})

    def do_PUT(self) -> None:
        """Handle PUT requests for updating an existing employee record."""
        parsed = urlparse(self.path)
        emp_id = self._parse_employee_id(parsed.path)
        if emp_id is None:
            self.send_json(HTTPStatus.NOT_FOUND, {"error": "API endpoint not found."})
            return

        try:
            payload = self.read_json_body()
            employee = update_employee(self.db_path, emp_id, payload)
        except (ValueError, json.JSONDecodeError) as exc:
            if isinstance(exc, ValidationError):
                self.send_json(
                    HTTPStatus.BAD_REQUEST,
                    {"error": "Validation failed.", "details": exc.errors},
                )
            elif isinstance(exc, DuplicateEmployeeError):
                self.send_json(HTTPStatus.CONFLICT, {"error": str(exc)})
            else:
                self.send_json(HTTPStatus.BAD_REQUEST, {"error": "Invalid JSON request body."})
            return

        if not employee:
            self.send_json(HTTPStatus.NOT_FOUND, {"error": "Employee not found."})
            return
        self.send_json(HTTPStatus.OK, {"employee": employee})

    def do_DELETE(self) -> None:
        """Handle DELETE requests for removing an employee record."""
        parsed = urlparse(self.path)
        emp_id = self._parse_employee_id(parsed.path)
        if emp_id is None:
            self.send_json(HTTPStatus.NOT_FOUND, {"error": "API endpoint not found."})
            return

        deleted = delete_employee(self.db_path, emp_id)
        if not deleted:
            self.send_json(HTTPStatus.NOT_FOUND, {"error": "Employee not found."})
            return
        self.send_json(HTTPStatus.OK, {"deleted_id": emp_id})


def create_server(
    host: str = "127.0.0.1",
    port: int = 8000,
    db_path: str | Path = DEFAULT_DB_PATH,
    *,
    quiet: bool = False,
) -> ThreadingHTTPServer:
    """Initialize the database and construct a configured HTTP server."""
    resolved_db = Path(db_path)
    init_db(resolved_db)

    class ConfiguredHandler(EMSRequestHandler):
        pass

    ConfiguredHandler.db_path = resolved_db
    server = ThreadingHTTPServer((host, port), ConfiguredHandler)
    server.quiet = quiet  # type: ignore[attr-defined]
    return server
