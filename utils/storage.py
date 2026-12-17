
import json
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


def load_data(file_path):
    """Load JSON data from a file."""
    path = Path(file_path)

    if not path.exists():
        return []

    try:
        with path.open("r", encoding="utf-8") as file:
            content = file.read().strip()

            if not content:
                return []

            data = json.loads(content)

        if not isinstance(data, list):
            raise ValueError("JSON data must contain a list.")

        return data

    except (json.JSONDecodeError, ValueError) as error:
        logger.error("Could not read %s: %s", path, error)
        raise

    except OSError as error:
        logger.error("File access error for %s: %s", path, error)
        raise

def save_data(file_path, data):
    """Save data as JSON."""
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    try:
        with path.open("w", encoding="utf-8") as file:
            json.dump(data, file, indent=4)

        logger.info("Data successfully saved to %s", path)

    except OSError as error:
        logger.error("Could not save data to %s: %s", path, error)
        raise
