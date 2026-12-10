# Employee Management System

A lightweight, zero-dependency Employee Management System built with **Python 3**, **SQLite**, and a responsive **HTML/CSS/JavaScript** web interface. Developed using a feature-branch Git workflow and maintained on GitHub.

## Features

- **Employee Registration**: Add new employees with automatic employee code generation and field validation.
- **Employee Listing & Search**: View all employees, filter by department or status, search by name/email/code, and monitor workforce KPIs.
- **Update Employee Details**: Edit employee roles, departments, salaries, and employment status.
- **Delete Employee Records**: Remove employee records safely with confirmation prompts.

## Tech Stack

- **Backend**: Python 3 standard library (`http.server`, `sqlite3`, `json`)
- **Frontend**: Vanilla HTML5, CSS3, and Fetch API JavaScript
- **Database**: SQLite (`employees.db`, ignored from version control)
- **Testing**: Python `unittest`

## Project Structure

```text
├── app.py               # Application entry point
├── ems/
│   ├── __init__.py
│   ├── db.py            # SQLite connection and schema initialization
│   ├── repository.py    # Employee CRUD & aggregate query functions
│   ├── server.py        # HTTP server and REST API routing
│   └── validators.py    # Input validation rules
├── static/
│   ├── index.html       # Web dashboard markup
│   ├── styles.css       # Application styling
│   └── app.js           # Frontend logic
├── tests/
│   ├── test_db.py           # Schema and payload validation tests
│   ├── test_registration.py # Employee registration tests
│   ├── test_listing.py      # Listing, search, filter, and stats tests
│   ├── test_update.py       # Employee update tests
│   └── test_delete.py       # Employee deletion tests
├── .gitignore
└── README.md
```

## REST API Endpoints

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/health` | Health check status |
| `GET` | `/api/stats` | Workforce summary statistics |
| `GET` | `/api/employees` | List employees (supports `?search=`, `?department=`, `?status=`) |
| `GET` | `/api/employees/<id>` | Fetch single employee record |
| `POST` | `/api/employees` | Register a new employee |
| `PUT` | `/api/employees/<id>` | Update existing employee details |
| `DELETE` | `/api/employees/<id>` | Delete an employee record |

## Setup & Running Locally

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd employee-management-system
   ```

2. **Start the application** (requires Python 3.10+)
   ```bash
   python app.py
   ```
   By default, the server starts at `http://127.0.0.1:8000`. You can customize host, port, or database path:
   ```bash
   python app.py --host 127.0.0.1 --port 8080 --db employees.db
   ```

3. **Run the test suite**
   ```bash
   python -m unittest discover -s tests -v
   ```

## Git Workflow

This project follows a feature-branch workflow:
- `main`: Stable production-ready branch.
- `feature/employee-registration`: Employee registration backend, UI, and tests.
- `feature/employee-listing`: Employee directory, search/filtering, and summary stats.
- `feature/employee-update`: Employee profile editing and update API.
- `feature/employee-delete`: Employee record deletion with confirmation UI.
