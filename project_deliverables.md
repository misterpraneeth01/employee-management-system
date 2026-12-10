# Employee Management System — Project Deliverables

## 1. Repository & Pull Request Links

- **GitHub Repository URL:** https://github.com/misterpraneeth01/employee-management-system
- **Clone URL:** `https://github.com/misterpraneeth01/employee-management-system.git`
- **Merged Pull Request (#1):** https://github.com/misterpraneeth01/employee-management-system/pull/1 (`feature/employee-delete` → `main`, merge commit `3154489`)

---

## 2. Application Architecture & Source Files

The **Employee Management System** is built with **Python 3** (standard library `http.server`, `sqlite3`, `json`, `unittest`) and a **vanilla HTML5/CSS3/JavaScript** dashboard with zero external dependencies.

- `app.py` — CLI entry point starting the web server and initializing SQLite
- `ems/db.py` — SQLite connection helper and `employees` schema initialization
- `ems/validators.py` — Input validation (`ValidationError`, required fields, email, non-negative salary, `YYYY-MM-DD` hire date, valid status)
- `ems/repository.py` — CRUD operations (`create_employee`, `list_employees`, `get_employee`, `get_workforce_stats`, `update_employee`, `delete_employee`)
- `ems/server.py` — REST API (`GET /api/health`, `GET /api/stats`, `GET/POST /api/employees`, `GET/PUT/DELETE /api/employees/<id>`) and static asset serving
- `static/index.html`, `static/styles.css`, `static/app.js` — Responsive workforce dashboard, KPI cards, search/filters, registration & edit modals, and delete confirmation dialog
- `tests/` — 17 automated unit and HTTP API tests across `test_db.py`, `test_registration.py`, `test_listing.py`, `test_update.py`, and `test_delete.py` (all 17 passing on `main`)
- `README.md` & `.gitignore` — Project documentation and exclusion rules (`__pycache__/`, `*.db`, `.venv/`, `.env`, editor/OS/log artifacts)

---

## 3. Git Branches & Commit History

| Branch | Purpose | Key Commits |
| :--- | :--- | :--- |
| `main` | Stable production branch | `705e1ca`, `a68293e`, merge commits `aa704dc`, `1283b05`, `7504e4f`, `3154489` |
| `feature/employee-registration` | Employee registration API, modal UI, tests | `dcb34d6`, `77a63d0` |
| `feature/employee-listing` | Listing, search/filter, workforce stats, tests | `b3487ba`, `a2bca32` |
| `feature/employee-update` | Employee editing (`PUT`), edit modal UI, tests | `fa00557`, `057b43f` |
| `feature/employee-delete` | Employee deletion (`DELETE`), confirmation modal, tests, API docs | `12b6804`, `40951fd` |

---

## 4. Screenshots

### Git CLI: Status, Remote, Branches, and Commit Graph
![Git CLI commands, branches, and commit history](docs/screenshots/git_cli_history.png)

### GitHub Repository Home & Rendered README
![GitHub Repository Home](docs/screenshots/github_repo_home.png)

### GitHub Branches (`main` + 4 Feature Branches)
![GitHub Branches](docs/screenshots/github_branches.png)

### GitHub Commit History on `main`
![GitHub Commits](docs/screenshots/github_commits.png)

### GitHub Merged Pull Request #1 (`feature/employee-delete` → `main`)
![GitHub Merged Pull Request](docs/screenshots/github_merged_pr.png)

### GitHub Insights Network Graph
![GitHub Network Graph](docs/screenshots/github_network_graph.png)

---

## 5. Short Project Summary: How Git & GitHub Were Used

The project was initialized locally on `main` with a `.gitignore` configuration (excluding bytecode, local SQLite databases, virtual environments, logs, and IDE files) and initial `README.md`, followed by the core database, validation, and HTTP server skeleton. Each major capability—registration, listing/filtering, updating, and deletion—was developed in isolation on a dedicated `feature/*` branch using descriptive conventional commit messages (`feat(...)`, `chore:`). Non-fast-forward merges (`--no-ff`) preserved clear branch topology in the commit graph. All local branches were pushed to the remote GitHub repository, where `feature/employee-delete` was reviewed and merged into `main` through Pull Request #1 while keeping all feature branches visible for auditability, and the final `main` branch was pulled back locally and verified with the full `unittest` suite (`17/17` passing).
