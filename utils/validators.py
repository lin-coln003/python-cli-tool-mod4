
def validate_name(name):
    if not isinstance(name, str) or not name.strip():
        raise ValueError("Name cannot be empty.")
    return name.strip()


def validate_title(title):
    if not isinstance(title, str) or not title.strip():
        raise ValueError("Title cannot be empty.")
    return title.strip()


def validate_role(role):
    if role not in ("admin", "user"):
        raise ValueError("Role must be either 'admin' or 'user'.")
    return role


def validate_status(status):
    valid_statuses = ("pending", "in_progress", "completed")

    if status not in valid_statuses:
        raise ValueError(
            f"Status must be one of: {', '.join(valid_statuses)}"
        )

    return status
