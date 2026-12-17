
import uuid


def generate_id():
    """Generate a unique identifier."""
    return str(uuid.uuid4())


def find_by_id(records, record_id):
    """Find a record by its ID."""
    for record in records:
        if record.get("id") == record_id:
            return record
    return None


def find_by_name(records, name):
    """Find a record by its name."""
    for record in records:
        if record.get("name", "").lower() == name.lower():
            return record
    return None


def find_by_title(records, title):
    """Find a record by its title."""
    for record in records:
        if record.get("title", "").lower() == title.lower():
            return record
    return None
