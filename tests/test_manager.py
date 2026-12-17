
import pytest
from manager import ProjectManager


def test_create_user_project_and_task(tmp_path):
    manager = ProjectManager(data_dir=tmp_path)

    user = manager.add_user("Alex", "alex@example.com")

    project = manager.add_project(
        user.id,
        "CLI Tool",
        "Project assignment",
        "2030-05-01"
    )

    task = manager.add_task(
        project.id,
        "Write tests",
        assigned_to=user.id
    )

    assert project.owner_id == user.id
    assert task.project_id == project.id
    assert task.assigned_to == user.id


def test_data_persists_after_restart(tmp_path):
    manager = ProjectManager(data_dir=tmp_path)

    manager.add_user("Alex", "alex@example.com")

    new_manager = ProjectManager(data_dir=tmp_path)

    assert len(new_manager.list_users()) == 1


def test_duplicate_email_is_rejected(tmp_path):
    manager = ProjectManager(data_dir=tmp_path)

    manager.add_user("Alex", "alex@example.com")

    with pytest.raises(ValueError):
        manager.add_user("Another Alex", "ALEX@example.com")


def test_invalid_project_owner_is_rejected(tmp_path):
    manager = ProjectManager(data_dir=tmp_path)

    with pytest.raises(ValueError):
        manager.add_project(
            999,
            "Invalid project",
            "",
            "2030-05-01"
        )


def test_delete_project_with_tasks_is_rejected(tmp_path):
    manager = ProjectManager(data_dir=tmp_path)

    user = manager.add_user("Alex", "alex@example.com")
    project = manager.add_project(
        user.id, "CLI Tool", "", "2030-05-01"
    )
    manager.add_task(project.id, "Testing")

    with pytest.raises(ValueError):
        manager.delete_project(project.id)
