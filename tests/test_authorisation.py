
import pytest

from models.user import User
from models.project import Project
from services.authorization import (
    AuthorizationService,
    AuthorizationError
)


class TestAuthorizationService:

    def test_admin_is_authorized(self):
        admin = User("Admin", role="admin")

        AuthorizationService.require_admin(admin)

    def test_regular_user_cannot_perform_admin_action(self):
        user = User("Alex")

        with pytest.raises(AuthorizationError):
            AuthorizationService.require_admin(user)

    def test_missing_actor_is_rejected(self):
        with pytest.raises(AuthorizationError):
            AuthorizationService.require_admin(None)

    def test_admin_can_access_any_project(self):
        admin = User("Admin", role="admin")
        project = Project("CLI Tool", user_id="user-1")

        AuthorizationService.require_owner_or_admin(admin, project)

    def test_owner_can_access_own_project(self):
        owner = User("Alex")
        owner.id = "user-1"

        project = Project("CLI Tool", user_id="user-1")

        AuthorizationService.require_owner_or_admin(owner, project)

    def test_user_cannot_access_another_users_project(self):
        user = User("Alex")
        user.id = "user-1"

        project = Project("CLI Tool", user_id="user-2")

        with pytest.raises(AuthorizationError):
            AuthorizationService.require_owner_or_admin(user, project)
