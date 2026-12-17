
class Task:
    VALID_STATUSES = ("pending", "in_progress", "completed")

    def __init__(self, title, project_id, status="pending", task_id=None):
        self.id = task_id
        self.title = self._validate_title(title)
        self.project_id = project_id
        self.status = status

    @staticmethod
    def _validate_title(title):
        if not isinstance(title, str) or not title.strip():
            raise ValueError("Task title cannot be empty.")
        return title.strip()

    @property
    def status(self):
        return self._status

    @status.setter
    def status(self, value):
        if value not in self.VALID_STATUSES:
            raise ValueError(
                f"Invalid status. Choose from: {', '.join(self.VALID_STATUSES)}"
            )
        self._status = value

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "project_id": self.project_id,
            "status": self.status
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            title=data["title"],
            project_id=data["project_id"],
            status=data.get("status", "pending"),
            task_id=data.get("id")
        )
