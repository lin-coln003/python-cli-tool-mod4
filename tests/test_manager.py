
import pytest

from manager import Manager
from services.authorization import AuthorizationError


@pytest.fixture
def manager(tmp_path):
    """Create a fresh manager with an authenticated admin."""
    instance = Manager(data_dir=tmp_path)
    admin = instance.bootstrap_admin("Test Admin")
    instance.admin_id = admin.id
    return instance


@pytest.fixture
def regular_user(manager):
    """Create a regular user for authorization tests."""
    return manager.add_user(
        "Alex",
        actor_id=manager.admin_id
    )


class TestUserManagement:

    def test_add_user(self, manager):
        user = manager.add_user(
            "Alex",
            actor_id=manager.admin_id
        )

        assert user.name == "Alex"
        assert user.role == "user"
        assert user.id is not None

    def test_add_admin(self, manager):
        user = manager.add_user(
            "Alex",
            role="admin",
            actor_id=manager.admin_id
        )

        assert user.is_admin() is True

    def test_bootstrap_admin(self, tmp_path):
        fresh_manager = Manager(data_dir=tmp_path)

        admin = fresh_manager.bootstrap_admin("Alex")

        assert admin.name == "Alex"
        assert admin.role == "admin"
        assert admin.is_admin()
        assert fresh_manager.get_user(admin.id) is not None

    def test_bootstrap_admin_only_works_once(self, tmp_path):
        fresh_manager = Manager(data_dir=tmp_path)

        fresh_manager.bootstrap_admin("Alex")

        with pytest.raises(ValueError, match="bootstrap"):
            fresh_manager.bootstrap_admin("John")

    def test_add_duplicate_user(self, manager):
        manager.add_user("Alex", actor_id=manager.admin_id)

        with pytest.raises(ValueError, match="already exists"):
            manager.add_user("Alex", actor_id=manager.admin_id)

    def test_find_user_by_name(self, manager):
        manager.add_user("Alex", actor_id=manager.admin_id)

        user = manager.find_user_by_name("Alex")

        assert user is not None
        assert user.name == "Alex"

    def test_find_nonexistent_user(self, manager):
        user = manager.find_user_by_name("Unknown")

        assert user is None

    def test_get_user_by_id(self, manager):
        created_user = manager.add_user(
            "Alex",
            actor_id=manager.admin_id
        )

        user = manager.get_user(created_user.id)

        assert user == created_user

    def test_update_user_name(self, manager):
        user = manager.add_user(
            "Alex",
            actor_id=manager.admin_id
        )

        updated_user = manager.update_user(
            user.id,
            name="Alexander",
            actor_id=manager.admin_id
        )

        assert updated_user.name == "Alexander"

    def test_update_user_role(self, manager):
        user = manager.add_user(
            "Alex",
            actor_id=manager.admin_id
        )

        updated_user = manager.update_user(
            user.id,
            role="admin",
            actor_id=manager.admin_id
        )

        assert updated_user.role == "admin"

    def test_update_user_with_duplicate_name(self, manager):
        first_user = manager.add_user(
            "Alex",
            actor_id=manager.admin_id
        )
        second_user = manager.add_user(
            "John",
            actor_id=manager.admin_id
        )

        with pytest.raises(
            ValueError,
            match="Another user already has this name"
        ):
            manager.update_user(
                second_user.id,
                name=first_user.name,
                actor_id=manager.admin_id
            )

    def test_update_user_with_invalid_role(self, manager):
        user = manager.add_user(
            "Alex",
            actor_id=manager.admin_id
        )

        with pytest.raises(ValueError, match="Invalid user role"):
            manager.update_user(
                user.id,
                role="moderator",
                actor_id=manager.admin_id
            )

    def test_update_nonexistent_user(self, manager):
        with pytest.raises(ValueError, match="User not found"):
            manager.update_user(
                "invalid-id",
                name="Alex",
                actor_id=manager.admin_id
            )

    def test_regular_user_cannot_add_user(self, manager, regular_user):
        with pytest.raises(AuthorizationError):
            manager.add_user(
                "John",
                actor_id=regular_user.id
            )

    def test_regular_user_cannot_promote_themselves(self, manager, regular_user):
        with pytest.raises(AuthorizationError):
            manager.update_user(
                regular_user.id,
                role="admin",
                actor_id=regular_user.id
            )


class TestProjectManagement:

    def test_add_project(self, manager):
        manager.add_user("Alex", actor_id=manager.admin_id)

        project = manager.add_project(
            "Alex",
            "CLI Tool",
            "A project management application",
            actor_id=manager.admin_id
        )

        assert project.title == "CLI Tool"
        assert project.description == "A project management application"
        assert project.id is not None

    def test_project_is_assigned_to_user(self, manager):
        user = manager.add_user("Alex", actor_id=manager.admin_id)

        project = manager.add_project(
            "Alex",
            "CLI Tool",
            actor_id=manager.admin_id
        )

        assert project.user_id == user.id
        assert project.id in user.project_ids

    def test_add_project_for_nonexistent_user(self, manager):
        with pytest.raises(ValueError, match="User not found"):
            manager.add_project(
                "Unknown",
                "CLI Tool",
                actor_id=manager.admin_id
            )

    def test_find_project_by_title(self, manager):
        manager.add_user("Alex", actor_id=manager.admin_id)
        manager.add_project(
            "Alex",
            "CLI Tool",
            actor_id=manager.admin_id
        )

        project = manager.find_project_by_title("CLI Tool")

        assert project is not None
        assert project.title == "CLI Tool"

    def test_get_project_by_id(self, manager):
        manager.add_user("Alex", actor_id=manager.admin_id)

        created_project = manager.add_project(
            "Alex",
            "CLI Tool",
            actor_id=manager.admin_id
        )

        project = manager.get_project(created_project.id)

        assert project == created_project

    def test_list_projects(self, manager):
        manager.add_user("Alex", actor_id=manager.admin_id)

        manager.add_project("Alex", "CLI Tool", actor_id=manager.admin_id)
        manager.add_project("Alex", "Website", actor_id=manager.admin_id)

        projects = manager.list_projects(actor_id=manager.admin_id)

        assert len(projects) == 2

    def test_list_projects_for_specific_user(self, manager):
        first_user = manager.add_user(
            "Alex",
            actor_id=manager.admin_id
        )
        manager.add_user("John", actor_id=manager.admin_id)

        manager.add_project("Alex", "CLI Tool", actor_id=manager.admin_id)
        manager.add_project("John", "Website", actor_id=manager.admin_id)

        projects = manager.list_projects(
            first_user.id,
            actor_id=manager.admin_id
        )

        assert len(projects) == 1
        assert projects[0].title == "CLI Tool"

    def test_update_project_title(self, manager):
        manager.add_user("Alex", actor_id=manager.admin_id)

        project = manager.add_project(
            "Alex",
            "CLI Tool",
            actor_id=manager.admin_id
        )

        updated_project = manager.update_project(
            project.id,
            title="Project Manager",
            actor_id=manager.admin_id
        )

        assert updated_project.title == "Project Manager"

    def test_update_nonexistent_project(self, manager):
        with pytest.raises(ValueError, match="Project not found"):
            manager.update_project(
                "invalid-id",
                title="New Title",
                actor_id=manager.admin_id
            )

    def test_user_cannot_modify_another_users_project(self, manager):
        first_user = manager.add_user(
            "Alex",
            actor_id=manager.admin_id
        )
        manager.add_user("John", actor_id=manager.admin_id)

        project = manager.add_project(
            "John",
            "John's Project",
            actor_id=manager.admin_id
        )

        with pytest.raises(AuthorizationError):
            manager.update_project(
                project.id,
                title="Unauthorized Change",
                actor_id=first_user.id
            )


class TestTaskManagement:

    def test_add_task(self, manager):
        manager.add_user("Alex", actor_id=manager.admin_id)
        manager.add_project("Alex", "CLI Tool", actor_id=manager.admin_id)

        task = manager.add_task(
            "CLI Tool",
            "Implement add-task",
            actor_id=manager.admin_id
        )

        assert task.title == "Implement add-task"
        assert task.status == "pending"
        assert task.id is not None

    def test_task_is_assigned_to_project(self, manager):
        manager.add_user("Alex", actor_id=manager.admin_id)

        project = manager.add_project(
            "Alex",
            "CLI Tool",
            actor_id=manager.admin_id
        )

        task = manager.add_task(
            "CLI Tool",
            "Implement add-task",
            actor_id=manager.admin_id
        )

        assert task.project_id == project.id
        assert task.id in project.task_ids

    def test_add_task_to_nonexistent_project(self, manager):
        with pytest.raises(ValueError, match="Project not found"):
            manager.add_task(
                "Unknown Project",
                "Implement feature",
                actor_id=manager.admin_id
            )

    def test_get_task_by_id(self, manager):
        manager.add_user("Alex", actor_id=manager.admin_id)
        manager.add_project("Alex", "CLI Tool", actor_id=manager.admin_id)

        created_task = manager.add_task(
            "CLI Tool",
            "Implement add-task",
            actor_id=manager.admin_id
        )

        task = manager.get_task(created_task.id)

        assert task == created_task

    def test_list_tasks(self, manager):
        manager.add_user("Alex", actor_id=manager.admin_id)
        manager.add_project("Alex", "CLI Tool", actor_id=manager.admin_id)

        manager.add_task("CLI Tool", "Implement add-task", actor_id=manager.admin_id)
        manager.add_task("CLI Tool", "Write tests", actor_id=manager.admin_id)

        tasks = manager.list_tasks(actor_id=manager.admin_id)

        assert len(tasks) == 2

    def test_list_tasks_for_specific_project(self, manager):
        manager.add_user("Alex", actor_id=manager.admin_id)

        manager.add_project("Alex", "CLI Tool", actor_id=manager.admin_id)
        second_project = manager.add_project(
            "Alex",
            "Website",
            actor_id=manager.admin_id
        )

        manager.add_task("CLI Tool", "Implement add-task", actor_id=manager.admin_id)
        manager.add_task("Website", "Build homepage", actor_id=manager.admin_id)

        tasks = manager.list_tasks(
            second_project.id,
            actor_id=manager.admin_id
        )

        assert len(tasks) == 1
        assert tasks[0].title == "Build homepage"

    def test_update_task_status(self, manager):
        manager.add_user("Alex", actor_id=manager.admin_id)
        manager.add_project("Alex", "CLI Tool", actor_id=manager.admin_id)

        task = manager.add_task(
            "CLI Tool",
            "Implement add-task",
            actor_id=manager.admin_id
        )

        updated_task = manager.update_task(
            task.id,
            status="completed",
            actor_id=manager.admin_id
        )

        assert updated_task.status == "completed"

    def test_update_task_title(self, manager):
        manager.add_user("Alex", actor_id=manager.admin_id)
        manager.add_project("Alex", "CLI Tool", actor_id=manager.admin_id)

        task = manager.add_task(
            "CLI Tool",
            "Implement add-task",
            actor_id=manager.admin_id
        )

        updated_task = manager.update_task(
            task.id,
            title="Implement task creation",
            actor_id=manager.admin_id
        )

        assert updated_task.title == "Implement task creation"

    def test_update_task_with_invalid_status(self, manager):
        manager.add_user("Alex", actor_id=manager.admin_id)
        manager.add_project("Alex", "CLI Tool", actor_id=manager.admin_id)

        task = manager.add_task(
            "CLI Tool",
            "Implement add-task",
            actor_id=manager.admin_id
        )

        with pytest.raises(ValueError):
            manager.update_task(
                task.id,
                status="invalid",
                actor_id=manager.admin_id
            )

    def test_update_nonexistent_task(self, manager):
        with pytest.raises(ValueError, match="Task not found"):
            manager.update_task(
                "invalid-id",
                status="completed",
                actor_id=manager.admin_id
            )

    def test_user_cannot_modify_another_users_task(self, manager):
        first_user = manager.add_user(
            "Alex",
            actor_id=manager.admin_id
        )
        manager.add_user("John", actor_id=manager.admin_id)

        project = manager.add_project(
            "John",
            "John's Project",
            actor_id=manager.admin_id
        )

        task = manager.add_task(
            "John's Project",
            "John's Task",
            actor_id=manager.admin_id
        )

        with pytest.raises(AuthorizationError):
            manager.update_task(
                task.id,
                status="completed",
                actor_id=first_user.id
            )


class TestPersistence:

    def test_users_persist_after_reload(self, tmp_path):
        first_manager = Manager(data_dir=tmp_path)
        admin = first_manager.bootstrap_admin("Alex")

        second_manager = Manager(data_dir=tmp_path)

        users = second_manager.list_users(actor_id=admin.id)

        assert len(users) == 1
        assert users[0].name == "Alex"

    def test_projects_persist_after_reload(self, tmp_path):
        first_manager = Manager(data_dir=tmp_path)
        admin = first_manager.bootstrap_admin("Alex")

        first_manager.add_project(
            "Alex",
            "CLI Tool",
            actor_id=admin.id
        )

        second_manager = Manager(data_dir=tmp_path)

        projects = second_manager.list_projects(actor_id=admin.id)

        assert len(projects) == 1
        assert projects[0].title == "CLI Tool"

    def test_tasks_persist_after_reload(self, tmp_path):
        first_manager = Manager(data_dir=tmp_path)
        admin = first_manager.bootstrap_admin("Alex")

        first_manager.add_project(
            "Alex",
            "CLI Tool",
            actor_id=admin.id
        )

        first_manager.add_task(
            "CLI Tool",
            "Implement add-task",
            actor_id=admin.id
        )

        second_manager = Manager(data_dir=tmp_path)

        tasks = second_manager.list_tasks(actor_id=admin.id)

        assert len(tasks) == 1
        assert tasks[0].title == "Implement add-task"
