
class AuthorizationError(Exception):
    """Raised when a user attempts an unauthorized operation."""


class AuthorizationService:
    @staticmethod
    def require_admin(actor):
        if actor is None:
            raise AuthorizationError("Authentication required.")

        if not actor.is_admin():
            raise AuthorizationError(
                "Permission denied. Administrator privileges required."
            )

    @staticmethod
    def require_owner_or_admin(actor, resource):
        if actor is None:
            raise AuthorizationError("Authentication required.")

        if actor.is_admin():
            return

        if actor.id != resource.user_id:
            raise AuthorizationError(
                "Permission denied. You do not own this resource."
            )
