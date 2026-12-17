
from models.person import Person


class User(Person):
    VALID_ROLES = ("user", "admin")

    def __init__(self, name, role="user", user_id=None):
        super().__init__(name)

        self.id = user_id
        self.role = role
        self._project_ids = []

    @property
    def role(self):
        return self._role

    @role.setter
    def role(self, value):
        if value not in self.VALID_ROLES:
            raise ValueError(
                f"Invalid role. Choose from: {', '.join(self.VALID_ROLES)}"
            )

        self._role = value

    @property
    def project_ids(self):
        return list(self._project_ids)

    def is_admin(self):
        return self.role == "admin"

    def add_project(self, project_id):
        if project_id not in self._project_ids:
            self._project_ids.append(project_id)

    def remove_project(self, project_id):
        if project_id in self._project_ids:
            self._project_ids.remove(project_id)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "role": self.role,
            "project_ids": list(self._project_ids)
        }

    @classmethod
    def from_dict(cls, data):
        user = cls(
            name=data["name"],
            role=data.get("role", "user"),
            user_id=data.get("id")
        )

        for project_id in data.get("project_ids", []):
            user.add_project(project_id)

        return user
