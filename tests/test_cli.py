
import json

import pytest

import main as cli


def create_admin(tmp_path, capsys):
    result = cli.main([
        "--data-dir", str(tmp_path),
        "bootstrap-admin",
        "--name", "Admin"
    ])
    assert result == 0
    capsys.readouterr()

    users = json.loads(
        (tmp_path / "users.json").read_text(encoding="utf-8")
    )
    return users[0]


def run_as_admin(tmp_path, admin, *arguments):
    return cli.main([
        "--data-dir", str(tmp_path),
        *arguments,
        "--actor-id", admin["id"]
    ])


def create_user(tmp_path, capsys, name="Alex"):
    admin = create_admin(tmp_path, capsys)

    run_as_admin(
        tmp_path,
        admin,
        "add-user",
        "--name", name
    )
    capsys.readouterr()

    users = json.loads(
        (tmp_path / "users.json").read_text(encoding="utf-8")
    )
    return next(user for user in users if user["name"] == name)


def create_project(tmp_path, capsys, title="CLI Tool"):
    admin = create_admin(tmp_path, capsys)
    create_user_with_existing_admin(
        tmp_path, capsys, admin, "Alex"
    )

    run_as_admin(
        tmp_path,
        admin,
        "add-project",
        "--user", "Alex",
        "--title", title,
        "--description", "A project for testing"
    )
    capsys.readouterr()

    projects = json.loads(
        (tmp_path / "projects.json").read_text(encoding="utf-8")
    )
    return projects[0]


def create_user_with_existing_admin(tmp_path, capsys, admin, name):
    run_as_admin(
        tmp_path,
        admin,
        "add-user",
        "--name", name
    )
    capsys.readouterr()


def create_task(tmp_path, capsys, title="Implement add-task"):
    admin = create_admin(tmp_path, capsys)
    create_user_with_existing_admin(
        tmp_path, capsys, admin, "Alex"
    )

    run_as_admin(
        tmp_path,
        admin,
        "add-project",
        "--user", "Alex",
        "--title", "CLI Tool",
        "--description", "A project for testing"
    )
    capsys.readouterr()

    run_as_admin(
        tmp_path,
        admin,
        "add-task",
        "--project", "CLI Tool",
        "--title", title
    )
    capsys.readouterr()

    tasks = json.loads(
        (tmp_path / "tasks.json").read_text(encoding="utf-8")
    )
    return tasks[0]


class TestBootstrap:

    def test_bootstrap_admin_command(self, tmp_path, capsys):
        result = cli.main([
            "--data-dir", str(tmp_path),
            "bootstrap-admin",
            "--name", "Admin"
        ])

        captured = capsys.readouterr()

        assert result == 0
        assert "Admin" in captured.out
        assert "ID:" in captured.out

    def test_bootstrap_admin_cannot_be_repeated(
        self, tmp_path, capsys
    ):
        create_admin(tmp_path, capsys)

        result = cli.main([
            "--data-dir", str(tmp_path),
            "bootstrap-admin",
            "--name", "Second Admin"
        ])

        captured = capsys.readouterr()

        assert result == 1
        assert "Error:" in captured.err


class TestAddCommands:

    def test_add_user_command(self, tmp_path, capsys):
        admin = create_admin(tmp_path, capsys)

        result = run_as_admin(
            tmp_path, admin,
            "add-user", "--name", "Alex"
        )

        captured = capsys.readouterr()

        assert result == 0
        assert "Alex" in captured.out

        users = json.loads(
            (tmp_path / "users.json").read_text()
        )
        alex = next(user for user in users if user["name"] == "Alex")
        assert alex["role"] == "user"

    def test_add_admin_user_command(self, tmp_path, capsys):
        admin = create_admin(tmp_path, capsys)

        result = run_as_admin(
            tmp_path, admin,
            "add-user",
            "--name", "Second Admin",
            "--role", "admin"
        )

        captured = capsys.readouterr()

        assert result == 0
        assert "admin" in captured.out

        users = json.loads(
            (tmp_path / "users.json").read_text()
        )
        created = next(
            user for user in users
            if user["name"] == "Second Admin"
        )
        assert created["role"] == "admin"

    def test_add_project_command(self, tmp_path, capsys):
        admin = create_admin(tmp_path, capsys)
        create_user_with_existing_admin(
            tmp_path, capsys, admin, "Alex"
        )

        result = run_as_admin(
            tmp_path, admin,
            "add-project",
            "--user", "Alex",
            "--title", "CLI Tool",
            "--description", "Testing project"
        )

        captured = capsys.readouterr()

        assert result == 0
        assert "CLI Tool" in captured.out

        projects = json.loads(
            (tmp_path / "projects.json").read_text()
        )
        assert len(projects) == 1
        assert projects[0]["title"] == "CLI Tool"
        assert projects[0]["description"] == "Testing project"

    def test_add_task_command(self, tmp_path, capsys):
        admin = create_admin(tmp_path, capsys)
        create_user_with_existing_admin(
            tmp_path, capsys, admin, "Alex"
        )

        run_as_admin(
            tmp_path, admin,
            "add-project",
            "--user", "Alex",
            "--title", "CLI Tool"
        )
        capsys.readouterr()

        result = run_as_admin(
            tmp_path, admin,
            "add-task",
            "--project", "CLI Tool",
            "--title", "Implement add-task"
        )

        captured = capsys.readouterr()

        assert result == 0
        assert "Implement add-task" in captured.out

        tasks = json.loads(
            (tmp_path / "tasks.json").read_text()
        )
        assert len(tasks) == 1
        assert tasks[0]["title"] == "Implement add-task"


class TestListCommands:

    @pytest.mark.parametrize(
        ("command", "message"),
        [
            ("list-projects", "No projects found."),
            ("list-tasks", "No tasks found."),
        ]
    )
    def test_empty_list_commands(
        self, tmp_path, capsys, command, message
    ):
        admin = create_admin(tmp_path, capsys)

        result = run_as_admin(tmp_path, admin, command)
        captured = capsys.readouterr()

        assert result == 0
        assert message in captured.out

    def test_list_users_command(self, tmp_path, capsys):
        admin = create_admin(tmp_path, capsys)

        run_as_admin(
            tmp_path, admin,
            "add-user", "--name", "Alex"
        )
        capsys.readouterr()

        result = run_as_admin(tmp_path, admin, "list-users")
        captured = capsys.readouterr()

        assert result == 0
        assert "Alex" in captured.out
        assert "Admin" in captured.out

    def test_list_projects_command(self, tmp_path, capsys):
        project = create_project(tmp_path, capsys)
        admin = json.loads(
            (tmp_path / "users.json").read_text()
        )[0]

        result = run_as_admin(
            tmp_path, admin, "list-projects"
        )
        captured = capsys.readouterr()

        assert result == 0
        assert project["title"] in captured.out

    def test_list_tasks_command(self, tmp_path, capsys):
        task = create_task(tmp_path, capsys)
        admin = json.loads(
            (tmp_path / "users.json").read_text()
        )[0]

        result = run_as_admin(tmp_path, admin, "list-tasks")
        captured = capsys.readouterr()

        assert result == 0
        assert task["title"] in captured.out


class TestViewCommands:

    def test_view_user_command(self, tmp_path, capsys):
        user = create_user(tmp_path, capsys)
        admin = json.loads(
            (tmp_path / "users.json").read_text()
        )[0]

        result = run_as_admin(
            tmp_path, admin,
            "view-user", "--id", user["id"]
        )
        captured = capsys.readouterr()

        assert result == 0
        assert user["id"] in captured.out
        assert "Alex" in captured.out
        assert "user" in captured.out

    def test_view_project_command(self, tmp_path, capsys):
        project = create_project(tmp_path, capsys)
        admin = json.loads(
            (tmp_path / "users.json").read_text()
        )[0]

        result = run_as_admin(
            tmp_path, admin,
            "view-project", "--id", project["id"]
        )
        captured = capsys.readouterr()

        assert result == 0
        assert project["id"] in captured.out
        assert "CLI Tool" in captured.out
        assert "A project for testing" in captured.out

    def test_view_task_command(self, tmp_path, capsys):
        task = create_task(tmp_path, capsys)
        admin = json.loads(
            (tmp_path / "users.json").read_text()
        )[0]

        result = run_as_admin(
            tmp_path, admin,
            "view-task", "--id", task["id"]
        )
        captured = capsys.readouterr()

        assert result == 0
        assert task["id"] in captured.out
        assert "Implement add-task" in captured.out
        assert "pending" in captured.out

    @pytest.mark.parametrize(
        ("command", "record_id", "message"),
        [
            ("view-user", "missing-user", "User not found."),
            ("view-project", "missing-project", "Project not found."),
            ("view-task", "missing-task", "Task not found."),
        ]
    )
    def test_view_missing_record(
        self, tmp_path, capsys, command, record_id, message
    ):
        admin = create_admin(tmp_path, capsys)

        result = run_as_admin(
            tmp_path, admin,
            command, "--id", record_id
        )
        captured = capsys.readouterr()

        assert result == 1
        assert message in captured.err


class TestUpdateCommands:

    def test_update_user_command(self, tmp_path, capsys):
        user = create_user(tmp_path, capsys)
        admin = json.loads(
            (tmp_path / "users.json").read_text()
        )[0]

        result = run_as_admin(
            tmp_path, admin,
            "update-user",
            "--id", user["id"],
            "--name", "Alex Updated",
            "--role", "admin"
        )
        captured = capsys.readouterr()

        assert result == 0
        assert "Alex Updated" in captured.out

        users = json.loads(
            (tmp_path / "users.json").read_text()
        )
        updated = next(
            item for item in users
            if item["id"] == user["id"]
        )
        assert updated["name"] == "Alex Updated"
        assert updated["role"] == "admin"

    def test_update_project_command(self, tmp_path, capsys):
        project = create_project(tmp_path, capsys)
        admin = json.loads(
            (tmp_path / "users.json").read_text()
        )[0]

        result = run_as_admin(
            tmp_path, admin,
            "update-project",
            "--id", project["id"],
            "--title", "Updated Project",
            "--description", "Updated description"
        )
        captured = capsys.readouterr()

        assert result == 0
        assert "Updated Project" in captured.out

        projects = json.loads(
            (tmp_path / "projects.json").read_text()
        )
        assert projects[0]["title"] == "Updated Project"
        assert projects[0]["description"] == "Updated description"

    def test_update_task_command(self, tmp_path, capsys):
        task = create_task(tmp_path, capsys)
        admin = json.loads(
            (tmp_path / "users.json").read_text()
        )[0]

        result = run_as_admin(
            tmp_path, admin,
            "update-task",
            "--id", task["id"],
            "--status", "completed"
        )
        captured = capsys.readouterr()

        assert result == 0
        assert "completed" in captured.out

        tasks = json.loads(
            (tmp_path / "tasks.json").read_text()
        )
        assert tasks[0]["status"] == "completed"


class TestCLIErrorHandling:

    def test_manager_value_error_is_handled(
        self, tmp_path, capsys
    ):
        admin = create_admin(tmp_path, capsys)

        result = run_as_admin(
            tmp_path, admin,
            "add-project",
            "--user", "Unknown",
            "--title", "CLI Tool"
        )
        captured = capsys.readouterr()

        assert result == 1
        assert "Error:" in captured.err
        assert "User not found." in captured.err

    def test_authorization_error_is_handled(
        self, tmp_path, capsys
    ):
        create_admin(tmp_path, capsys)

        result = cli.main([
            "--data-dir", str(tmp_path),
            "list-users",
            "--actor-id", "invalid-id"
        ])
        captured = capsys.readouterr()

        assert result == 1
        assert "Error:" in captured.err

    def test_os_error_is_handled(
        self, tmp_path, capsys, monkeypatch
    ):
        def raise_os_error(*args, **kwargs):
            raise OSError("Storage unavailable")

        monkeypatch.setattr(cli, "Manager", raise_os_error)

        result = cli.main([
            "--data-dir", str(tmp_path),
            "bootstrap-admin",
            "--name", "Admin"
        ])
        captured = capsys.readouterr()

        assert result == 1
        assert "Storage unavailable" in captured.err

    def test_missing_required_argument(self):
        with pytest.raises(SystemExit) as error:
            cli.main(["add-user"])

        assert error.value.code == 2

    def test_help_command(self, capsys):
        with pytest.raises(SystemExit) as error:
            cli.main(["--help"])

        captured = capsys.readouterr()

        assert error.value.code == 0
        assert "CLI Project Management System" in captured.out
