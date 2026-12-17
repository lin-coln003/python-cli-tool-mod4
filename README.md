# CLI Project Management System

A command-line project management application built with Python. It allows administrators and users to manage users, projects, and tasks through a structured CLI, with JSON-based data persistence.

## Features

- **User management:** Create, view, list, and update users.
- **Role-based access control:** Supports administrator and regular user roles.
- **Project management:** Create, view, list, and update projects.
- **Task management:** Create, view, list, and update tasks.
- **Data persistence:** Stores users, projects, and tasks in JSON files.
- **Authorization:** Administrators can manage all records; regular users are restricted to their own projects and tasks.
- **Rich terminal interface:** Uses formatted tables, panels, and colored messages.
- **Validation and error handling:** Handles invalid input, missing records, storage errors, and unauthorized operations.
- **Automated testing:** Uses pytest and pytest-cov.

## Technology Stack

- Python 3.15
- argparse — command-line argument parsing
- Rich — terminal formatting and output
- JSON — persistent data storage
- pytest — automated testing
- pytest-cov — test coverage reporting
- Pipenv — virtual environment and dependency management

## Project Structure

```text
cli-tool/
├── data/
│   ├── users.json
│   ├── projects.json
│   └── tasks.json
├── models/
│   ├── __init__.py
│   ├── person.py
│   ├── user.py
│   ├── project.py
│   └── task.py
├── services/
│   ├── __init__.py
│   └── authorization.py
├── tests/
│   ├── __init__.py
│   ├── test_authorisation.py
│   ├── test_cli.py
│   ├── test_integration.py
│   ├── test_manager.py
│   ├── test_models.py
│   ├── test_storage.py
│   └── test_utils.py
├── utils/
│   ├── __init__.py
│   ├── helpers.py
│   ├── storage.py
│   └── validators.py
├── main.py
├── manager.py
├── Pipfile
├── Pipfile.lock
├── requirements.txt
└── README.md
```

## Installation

### Prerequisites

- Python 3.15
- Pipenv
- Git

### Clone the repository

```bash
git clone https://github.com/lin-coln003/python-cli-tool-mod4.git
cd python-cli-tool-mod4
```

### Install dependencies

```bash
pipenv install --dev
```

### Activate the environment

```bash
pipenv shell
```

Alternatively, run commands directly through Pipenv:

```bash
pipenv run python main.py --help
```

## Getting Started

### 1. Bootstrap the first administrator

The application requires an administrator before protected operations can be performed.

```bash
pipenv run python main.py bootstrap-admin --name "Admin"
```

The application prints the administrator's ID. Keep this ID because it is required for subsequent authorized commands.

Bootstrap is only permitted when the user database is empty.

### 2. Create a user

```bash
pipenv run python main.py add-user \
  --name "Alex" \
  --actor-id "ADMIN_ID"
```

### 3. Create a project

```bash
pipenv run python main.py add-project \
  --user "Alex" \
  --title "CLI Tool" \
  --description "A project management application" \
  --actor-id "ADMIN_ID"
```

### 4. Create a task

```bash
pipenv run python main.py add-task \
  --project "CLI Tool" \
  --title "Implement task management" \
  --actor-id "ADMIN_ID"
```

### 5. List records

```bash
pipenv run python main.py list-users --actor-id "ADMIN_ID"

pipenv run python main.py list-projects --actor-id "ADMIN_ID"

pipenv run python main.py list-tasks --actor-id "ADMIN_ID"
```

### 6. View individual records

Use the relevant record ID:

```bash
pipenv run python main.py view-user \
  --id "USER_ID" \
  --actor-id "ADMIN_ID"

pipenv run python main.py view-project \
  --id "PROJECT_ID" \
  --actor-id "ADMIN_ID"

pipenv run python main.py view-task \
  --id "TASK_ID" \
  --actor-id "ADMIN_ID"
```

### 7. Update records

Update a user:

```bash
pipenv run python main.py update-user \
  --id "USER_ID" \
  --name "Alex Updated" \
  --actor-id "ADMIN_ID"
```

Update a project:

```bash
pipenv run python main.py update-project \
  --id "PROJECT_ID" \
  --title "Updated Project" \
  --description "Updated project description" \
  --actor-id "ADMIN_ID"
```

Update a task:

```bash
pipenv run python main.py update-task \
  --id "TASK_ID" \
  --status completed \
  --actor-id "ADMIN_ID"
```

Valid task statuses:

- `pending`
- `in_progress`
- `completed`

## Authorization Model

The application uses role-based access control.

| Operation | Administrator | Regular user |
|---|---|---|
| Create users | Yes | No |
| List users | Yes | No |
| Update users and roles | Yes | No |
| Create projects | Yes | Own projects |
| View projects | All | Own projects |
| Update projects | All | Own projects |
| Create tasks | All projects | Own projects |
| View tasks | All projects | Own projects |
| Update tasks | All projects | Own projects |

The CLI requires an `--actor-id` for protected commands.

**Security note:** This is an educational authorization implementation. Actor IDs identify the claimed user but are not verified through passwords or authenticated sessions. It demonstrates access-control logic, not production-grade authentication.

## Data Persistence

The application stores records in three JSON files:

- `data/users.json`
- `data/projects.json`
- `data/tasks.json`

Each record has a unique identifier. Users reference their projects, projects reference their tasks, and tasks reference their parent projects.

The storage utilities handle loading and saving application data. Atomic file-writing techniques help protect existing data from incomplete writes.

A custom data directory can be supplied before the subcommand:

```bash
pipenv run python main.py \
  --data-dir ./test-data \
  bootstrap-admin \
  --name "Admin"
```

## Running Tests

Run the complete test suite:

```bash
pipenv run pytest -v
```

Run tests with coverage:

```bash
pipenv run pytest --cov=. --cov-report=term-missing
```

The project includes unit tests for models, storage, validation, authorization, and manager operations, as well as CLI and integration tests.

## Development

The project uses a modular structure to separate responsibilities:

- `models/` — application entities and their relationships.
- `services/` — authorization and business-level services.
- `utils/` — validation, storage, and reusable helper functions.
- `manager.py` — coordinates application operations and persistence.
- `main.py` — parses CLI commands and presents terminal output.
- `tests/` — automated unit, CLI, authorization, and integration tests.

## License

This project was developed as an educational software engineering project.