
from models.person import Person


class User(Person):
    def __init__(self, name, role="user", user_id=None):
        super().__init__(name)

        if role not in ("user", "admin"):
            raise ValueError("Role must be 'user' or 'admin'.")

        self.id = user_id
        self.role = role
        self.project_ids = []

    def is_admin(self):
        return self.role == "admin"

    def add_project(self, project_id):
        if project_id not in self.project_ids:
            self.project_ids.append(project_id)

    def remove_project(self, project_id):
        if project_id in self.project_ids:
            self.project_ids.remove(project_id)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "role": self.role,
            "project_ids": self.project_ids
        }

    @classmethod
    def from_dict(cls, data):
        user = cls(
            name=data["name"],
            role=data.get("role", "user"),
            user_id=data.get("id")
        )
        user.project_ids = data.get("project_ids", [])
        return user
