
from pathlib import Path

from models.user import User
from models.project import Project
from models.task import Task

from utils.storage import load_data, save_data
from utils.helpers import generate_id


class Manager:
    def __init__(self, data_dir="data"):
        self.data_dir = Path(data_dir)

        self.users_file = self.data_dir / "users.json"
        self.projects_file = self.data_dir / "projects.json"
        self.tasks_file = self.data_dir / "tasks.json"

        self.users = []
        self.projects = []
        self.tasks = []

        self.load_all()

    # -------------------------
    # Data loading and saving
    # -------------------------

    def load_all(self):
        self.users = [
            User.from_dict(item)
            for item in load_data(self.users_file)
        ]

        self.projects = [
            Project.from_dict(item)
            for item in load_data(self.projects_file)
        ]

        self.tasks = [
            Task.from_dict(item)
            for item in load_data(self.tasks_file)
        ]

    def save_users(self):
        save_data(
            self.users_file,
            [user.to_dict() for user in self.users]
        )

    def save_projects(self):
        save_data(
            self.projects_file,
            [project.to_dict() for project in self.projects]
        )

    def save_tasks(self):
        save_data(
            self.tasks_file,
            [task.to_dict() for task in self.tasks]
        )

    # -------------------------
    # Administrator bootstrap
    # -------------------------

    def bootstrap_admin(self, name):
        if self.users:
            raise ValueError(
                "Administrator bootstrap is only allowed when no users exist."
            )

        admin = User(
            name=name,
            role="admin",
            user_id=generate_id()
        )

        self.users.append(admin)
        self.save_users()

        return admin

    # -------------------------
    # User management
    # -------------------------

    def add_user(self, name, role="user"):
        if any(
            user.name.lower() == name.strip().lower()
            for user in self.users
        ):
            raise ValueError("A user with this name already exists.")

        user = User(
            name=name,
            role=role,
            user_id=generate_id()
        )

        self.users.append(user)
        self.save_users()

        return user

    def get_user(self, user_id):
        for user in self.users:
            if user.id == user_id:
                return user

        return None

    def find_user_by_name(self, name):
        for user in self.users:
            if user.name.lower() == name.lower():
                return user

        return None

    def list_users(self):
        return self.users

    def update_user(self, user_id, name=None, role=None):
        user = self.get_user(user_id)

        if not user:
            raise ValueError("User not found.")

        if name is not None:
            existing = self.find_user_by_name(name)

            if existing and existing.id != user_id:
                raise ValueError("Another user already has this name.")

            user.name = name

        if role is not None:
            if role not in ("user", "admin"):
                raise ValueError("Invalid user role.")

            user.role = role

        self.save_users()
        return user

    # -------------------------
    # Project management
    # -------------------------

    def add_project(self, user_name, title, description=""):
        user = self.find_user_by_name(user_name)

        if not user:
            raise ValueError("User not found.")

        project = Project(
            title=title,
            user_id=user.id,
            description=description,
            project_id=generate_id()
        )

        self.projects.append(project)
        user.add_project(project.id)

        self.save_projects()
        self.save_users()

        return project

    def get_project(self, project_id):
        for project in self.projects:
            if project.id == project_id:
                return project

        return None

    def find_project_by_title(self, title):
        for project in self.projects:
            if project.title.lower() == title.lower():
                return project

        return None

    def list_projects(self, user_id=None):
        if user_id:
            return [
                project for project in self.projects
                if project.user_id == user_id
            ]

        return self.projects

    def update_project(self, project_id, title=None, description=None):
        project = self.get_project(project_id)

        if not project:
            raise ValueError("Project not found.")

        if title is not None:
            project.title = Project._validate_title(title)

        if description is not None:
            project.description = description

        self.save_projects()
        return project

    # -------------------------
    # Task management
    # -------------------------

    def add_task(self, project_title, title):
        project = self.find_project_by_title(project_title)

        if not project:
            raise ValueError("Project not found.")

        task = Task(
            title=title,
            project_id=project.id,
            task_id=generate_id()
        )

        self.tasks.append(task)
        project.add_task(task.id)

        self.save_tasks()
        self.save_projects()

        return task

    def get_task(self, task_id):
        for task in self.tasks:
            if task.id == task_id:
                return task

        return None

    def list_tasks(self, project_id=None):
        if project_id:
            return [
                task for task in self.tasks
                if task.project_id == project_id
            ]

        return self.tasks

    def update_task(self, task_id, title=None, status=None):
        task = self.get_task(task_id)

        if not task:
            raise ValueError("Task not found.")

        if title is not None:
            task.title = Task._validate_title(title)

        if status is not None:
            task.status = status

        self.save_tasks()
        return task
