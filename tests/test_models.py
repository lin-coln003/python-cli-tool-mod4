
import pytest
from models import Person, User, Project, Task


def test_user_inherits_person():
    user = User("Alex", "alex@example.com", user_id=1)

    assert isinstance(user, Person)
    assert user.name == "Alex"
    assert user.email == "alex@example.com"
    assert user.id == 1


def test_user_email_is_normalized():
    user = User("Alex", "ALEX@EXAMPLE.COM", user_id=1)

    assert user.email == "alex@example.com"


def test_invalid_email_is_rejected():
    with pytest.raises(ValueError):
        User("Alex", "invalid-email", user_id=1)


def test_project_relationship():
    project = Project(
        "CLI Tool",
        "Project management application",
        "2030-05-01",
        owner_id=1,
        project_id=1
    )

    assert project.owner_id == 1
    assert project.title == "CLI Tool"


def test_task_relationship():
    task = Task(
        "Write tests",
        project_id=1,
        assigned_to=1,
        task_id=1
    )

    assert task.project_id == 1
    assert task.assigned_to == 1
    assert task.status == "pending"


def test_invalid_task_status():
    task = Task("Testing", project_id=1)

    with pytest.raises(ValueError):
        task.status = "invalid"


def test_complete_task():
    task = Task("Testing", project_id=1)

    task.complete()

    assert task.status == "completed"


def test_model_serialization():
    user = User("Alex", "alex@example.com", user_id=1)

    restored = User.from_dict(user.to_dict())

    assert restored.to_dict() == user.to_dict()
