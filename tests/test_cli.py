
import json

from main import main


class TestAddCommands:
    def test_add_user_command(self, tmp_path, capsys):
        result = main([
            "--data-dir", str(tmp_path),
            "add-user",
            "--name", "Alex"
        ])

        captured = capsys.readouterr()

        assert result == 0
        assert "Alex" in captured.out

        users = json.loads((tmp_path / "users.json").read_text())
        assert len(users) == 1
        assert users[0]["name"] == "Alex"

    def test_add_project_command(self, tmp_path, capsys):
        main(["--data-dir", str(tmp_path), "add-user", "--name", "Alex"])
        capsys.readouterr()

        result = main([
            "--data-dir", str(tmp_path),
            "add-project",
            "--user", "Alex",
            "--title", "CLI Tool"
        ])

        captured = capsys.readouterr()

        assert result == 0
        assert "CLI Tool" in captured.out

        projects = json.loads((tmp_path / "projects.json").read_text())
        assert len(projects) == 1
        assert projects[0]["title"] == "CLI Tool"

    def test_add_task_command(self, tmp_path, capsys):
        main(["--data-dir", str(tmp_path), "add-user", "--name", "Alex"])
        capsys.readouterr()

        main([
            "--data-dir", str(tmp_path),
            "add-project",
            "--user", "Alex",
            "--title", "CLI Tool"
        ])
        capsys.readouterr()

        result = main([
            "--data-dir", str(tmp_path),
            "add-task",
            "--project", "CLI Tool",
            "--title", "Implement add-task"
        ])

        captured = capsys.readouterr()

        assert result == 0
        assert "Implement add-task" in captured.out

        tasks = json.loads((tmp_path / "tasks.json").read_text())
        assert len(tasks) == 1
        assert tasks[0]["title"] == "Implement add-task"


class TestListCommands:
    def test_list_users_command(self, tmp_path, capsys):
        main(["--data-dir", str(tmp_path), "add-user", "--name", "Alex"])
        capsys.readouterr()

        result = main([
            "--data-dir", str(tmp_path),
            "list-users"
        ])

        captured = capsys.readouterr()

        assert result == 0
        assert "Alex" in captured.out

    def test_list_projects_command(self, tmp_path, capsys):
        main(["--data-dir", str(tmp_path), "add-user", "--name", "Alex"])
        capsys.readouterr()

        main([
            "--data-dir", str(tmp_path),
            "add-project",
            "--user", "Alex",
            "--title", "CLI Tool"
        ])
        capsys.readouterr()

        result = main([
            "--data-dir", str(tmp_path),
            "list-projects"
        ])

        captured = capsys.readouterr()

        assert result == 0
        assert "CLI Tool" in captured.out

    def test_list_tasks_command(self, tmp_path, capsys):
        main(["--data-dir", str(tmp_path), "add-user", "--name", "Alex"])
        capsys.readouterr()

        main([
            "--data-dir", str(tmp_path),
            "add-project",
            "--user", "Alex",
            "--title", "CLI Tool"
        ])
        capsys.readouterr()

        main([
            "--data-dir", str(tmp_path),
            "add-task",
            "--project", "CLI Tool",
            "--title", "Implement add-task"
        ])
        capsys.readouterr()

        result = main([
            "--data-dir", str(tmp_path),
            "list-tasks"
        ])

        captured = capsys.readouterr()

        assert result == 0
        assert "Implement add-task" in captured.out


class TestUpdateCommands:
    def test_update_task_command(self, tmp_path, capsys):
        main(["--data-dir", str(tmp_path), "add-user", "--name", "Alex"])
        capsys.readouterr()

        main([
            "--data-dir", str(tmp_path),
            "add-project",
            "--user", "Alex",
            "--title", "CLI Tool"
        ])
        capsys.readouterr()

        main([
            "--data-dir", str(tmp_path),
            "add-task",
            "--project", "CLI Tool",
            "--title", "Implement add-task"
        ])
        capsys.readouterr()

        tasks = json.loads((tmp_path / "tasks.json").read_text())
        task_id = tasks[0]["id"]

        result = main([
            "--data-dir", str(tmp_path),
            "update-task",
            "--id", task_id,
            "--status", "completed"
        ])

        captured = capsys.readouterr()

        assert result == 0
        assert "completed" in captured.out

        updated_tasks = json.loads((tmp_path / "tasks.json").read_text())
        assert updated_tasks[0]["status"] == "completed"
