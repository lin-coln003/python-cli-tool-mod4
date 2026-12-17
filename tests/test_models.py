
import pytest

from models.person import Person
from models.user import User
from models.project import Project
from models.task import Task


class TestPerson:
    def test_person_creation(self):
        person = Person("Alex")
        assert person.name == "Alex"

    def test_person_rejects_empty_name(self):
        with pytest.raises(ValueError):
            Person("")

    def test_person_rejects_whitespace_name(self):
        with pytest.raises(ValueError):
            Person("   ")

    def test_person_name_is_trimmed(self):
        person = Person(" Alex ")
        assert person.name == "Alex"

    def test_person_name_can_be_updated(self):
        person = Person("Alex")
        person.name = "Alexander"
        assert person.name == "Alexander"


class TestUser:
    def test_user_creation(self):
        user = User("Alex", role="admin", user_id="user-1")

        assert user.name == "Alex"
        assert user.role == "admin"
        assert user.id == "user-1"

    def test_user_inherits_person(self):
        user = User("Alex")
        assert isinstance(user, Person)

    def test_user_default_role(self):
        user = User("Alex")
        assert user.role == "user"

    def test_user_admin_check(self):
        admin = User("Alex", role="admin")
        regular_user = User("John")

        assert admin.is_admin() is True
        assert regular_user.is_admin() is False

    def test_user_rejects_invalid_role(self):
        with pytest.raises(ValueError):
            User("Alex", role="superuser")

    def test_user_add_project(self):
        user = User("Alex")
        user.add_project("project-1")

        assert "project-1" in user.project_ids

    def test_user_does_not_add_duplicate_project(self):
        user = User("Alex")
        user.add_project("project-1")
        user.add_project("project-1")

        assert user.project_ids == ["project-1"]

    def test_user_remove_project(self):
        user = User("Alex")
        user.add_project("project-1")
        user.remove_project("project-1")

        assert user.project_ids == []


class TestProject:
    def test_project_creation(self):
        project = Project(
            title="CLI Tool",
            user_id="user-1",
            project_id="project-1"
        )

        assert project.title == "CLI Tool"
        assert project.user_id == "user-1"
        assert project.id == "project-1"

    def test_project_rejects_empty_title(self):
        with pytest.raises(ValueError):
            Project("", user_id="user-1")

    def test_project_add_task(self):
        project = Project("CLI Tool", user_id="user-1")
        project.add_task("task-1")

        assert "task-1" in project.task_ids

    def test_project_does_not_add_duplicate_task(self):
        project = Project("CLI Tool", user_id="user-1")
        project.add_task("task-1")
        project.add_task("task-1")

        assert project.task_ids == ["task-1"]

    def test_project_remove_task(self):
        project = Project("CLI Tool", user_id="user-1")
        project.add_task("task-1")
        project.remove_task("task-1")

        assert project.task_ids == []


class TestTask:
    def test_task_creation(self):
        task = Task(
            title="Implement add-task",
            project_id="project-1"
        )

        assert task.title == "Implement add-task"
        assert task.project_id == "project-1"
        assert task.status == "pending"

    def test_task_default_status(self):
        task = Task("Implement add-task", "project-1")
        assert task.status == "pending"

    def test_task_status_update(self):
        task = Task("Implement add-task", "project-1")
        task.status = "completed"

        assert task.status == "completed"

    def test_task_rejects_invalid_status(self):
        task = Task("Implement add-task", "project-1")

        with pytest.raises(ValueError):
            task.status = "invalid"

    def test_task_rejects_empty_title(self):
        with pytest.raises(ValueError):
            Task("", "project-1")
