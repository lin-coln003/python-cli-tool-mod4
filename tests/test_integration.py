
import json

import pytest

from manager import Manager


class TestProjectWorkflow:

    def test_complete_project_workflow(self, tmp_path):
        manager = Manager(data_dir=tmp_path)
        admin = manager.bootstrap_admin("Admin")


        user = manager.add_user(
            "Alex",
            actor_id=admin.id
        )

        project = manager.add_project(
            user_name="Alex",
            title="CLI Tool",
            description="A command-line project management system",
            actor_id=admin.id
        )


        task1 = manager.add_task(
            project_title="CLI Tool",
            title="Implement add-task",
            actor_id=admin.id
        )

        task2 = manager.add_task(
            project_title="CLI Tool",
            title="Write tests",
            actor_id=admin.id
        )

        manager.update_task(
            task_id=task1.id,
            status="completed",
            actor_id=admin.id
        )

        assert project.id in user.project_ids
        assert task1.id in project.task_ids
        assert task2.id in project.task_ids

        assert task1.status == "completed"
        assert task2.status == "pending"

    def test_workflow_survives_manager_reload(self, tmp_path):
        manager = Manager(data_dir=tmp_path)
        admin = manager.bootstrap_admin("Admin")

        user = manager.add_user(
            "Alex",
            actor_id=admin.id
        )
        project = manager.add_project(
            "Alex",
            "CLI Tool",
            actor_id=admin.id
        )
        task = manager.add_task(
            "CLI Tool",
            "Implement tests",
            actor_id=admin.id
        )

        reloaded_manager = Manager(data_dir=tmp_path)

        loaded_user = reloaded_manager.get_user(user.id)
        loaded_project = reloaded_manager.get_project(project.id)
        loaded_task = reloaded_manager.get_task(task.id)

        assert loaded_user is not None
        assert loaded_project is not None
        assert loaded_task is not None

        assert loaded_project.id in loaded_user.project_ids
        assert loaded_task.id in loaded_project.task_ids


class TestDataIntegrity:

    def test_invalid_project_owner_does_not_create_project(
        self, tmp_path
    ):
        manager = Manager(data_dir=tmp_path)
        admin = manager.bootstrap_admin("Admin")

        with pytest.raises(ValueError, match="User not found"):
            manager.add_project(
                user_name="Unknown",
                title="CLI Tool",
                actor_id=admin.id
            )

        assert manager.list_projects(actor_id=admin.id) == []

    def test_invalid_project_does_not_create_task(self, tmp_path):
        manager = Manager(data_dir=tmp_path)
        admin = manager.bootstrap_admin("Admin")

        with pytest.raises(ValueError, match="Project not found"):
            manager.add_task(
                project_title="Unknown Project",
                title="Implement tests",
                actor_id=admin.id
            )

        assert manager.list_tasks(actor_id=admin.id) == []

    def test_invalid_task_update_preserves_existing_status(
        self, tmp_path
    ):
        manager = Manager(data_dir=tmp_path)
        admin = manager.bootstrap_admin("Admin")

        manager.add_user(
            "Alex",
            actor_id=admin.id
        )
        project = manager.add_project(
            "Alex",
            "CLI Tool",
            actor_id=admin.id
        )
        task = manager.add_task(
            "CLI Tool",
            "Implement tests",
            actor_id=admin.id
        )

        with pytest.raises(ValueError, match="Invalid status"):
            manager.update_task(
                task_id=task.id,
                status="invalid_status",
                actor_id=admin.id
            )

        assert task.status == "pending"

        tasks = json.loads(
            (tmp_path / "tasks.json").read_text(encoding="utf-8")
        )

        assert tasks[0]["status"] == "pending"

    def test_duplicate_user_does_not_create_second_record(
        self, tmp_path
    ):
        manager = Manager(data_dir=tmp_path)
        admin = manager.bootstrap_admin("Admin")

        manager.add_user(
            "Alex",
            actor_id=admin.id
        )

        with pytest.raises(ValueError, match="already exists"):
            manager.add_user(
                "Alex",
                actor_id=admin.id
            )

        assert len(manager.list_users(actor_id=admin.id)) == 2
