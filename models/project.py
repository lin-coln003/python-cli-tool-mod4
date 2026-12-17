
class Project:
    def __init__(self, title, user_id, description="", project_id=None):
        self.id = project_id
        self.title = self._validate_title(title)
        self.user_id = user_id
        self.description = description
        self.task_ids = []

    @staticmethod
    def _validate_title(title):
        if not isinstance(title, str) or not title.strip():
            raise ValueError("Project title cannot be empty.")
        return title.strip()

    def add_task(self, task_id):
        if task_id not in self.task_ids:
            self.task_ids.append(task_id)

    def remove_task(self, task_id):
        if task_id in self.task_ids:
            self.task_ids.remove(task_id)

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "user_id": self.user_id,
            "description": self.description,
            "task_ids": self.task_ids
        }

    @classmethod
    def from_dict(cls, data):
        project = cls(
            title=data["title"],
            user_id=data["user_id"],
            description=data.get("description", ""),
            project_id=data.get("id")
        )
        project.task_ids = data.get("task_ids", [])
        return project
