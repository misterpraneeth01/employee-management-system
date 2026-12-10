"""Entry point for running the Employee Management System web server."""

from __future__ import annotations

import argparse

from ems.db import DEFAULT_DB_PATH
from ems.server import create_server


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the Employee Management System.")
    parser.add_argument("--host", default="127.0.0.1", help="Host interface to bind")
    parser.add_argument("--port", type=int, default=8000, help="Port to listen on")
    parser.add_argument("--db", default=str(DEFAULT_DB_PATH), help="Path to SQLite DB")
    args = parser.parse_args()

    server = create_server(host=args.host, port=args.port, db_path=args.db)
    print(f"Employee Management System running at http://{args.host}:{args.port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down server...")
        server.server_close()


if __name__ == "__main__":
    main()
