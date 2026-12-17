
import json
import logging
import os
import tempfile
from pathlib import Path


logger = logging.getLogger(__name__)


def load_data(file_path):
    """Load and validate JSON list data from a file."""
    path = Path(file_path)

    try:
        with path.open("r", encoding="utf-8") as file:
            content = file.read().strip()

        if not content:
            return []

        data = json.loads(content)

        if not isinstance(data, list):
            raise ValueError("JSON data must contain a list.")

        if not all(isinstance(item, dict) for item in data):
            raise ValueError("Every item in the JSON list must be an object.")

        return data

    except FileNotFoundError:
        logger.info("Data file does not exist yet: %s", path)
        return []

    except (json.JSONDecodeError, ValueError) as error:
        logger.error("Could not read %s: %s", path, error)
        raise

    except OSError as error:
        logger.error("File access error for %s: %s", path, error)
        raise


def save_data(file_path, data):
    """Atomically save data as JSON."""
    path = Path(file_path)
    temp_path = None

    try:
        path.parent.mkdir(parents=True, exist_ok=True)

        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=path.parent,
            prefix=f".{path.name}.",
            suffix=".tmp",
            delete=False
        ) as file:
            temp_path = Path(file.name)

            json.dump(
                data,
                file,
                indent=4,
                ensure_ascii=False,
                allow_nan=False
            )

            file.flush()
            os.fsync(file.fileno())

        os.replace(temp_path, path)
        temp_path = None

        logger.info("Data successfully saved to %s", path)

    except (OSError, TypeError, ValueError) as error:
        logger.error("Could not save data to %s: %s", path, error)
        raise

    finally:
        if temp_path is not None:
            try:
                temp_path.unlink(missing_ok=True)
            except OSError:
                logger.warning(
                    "Could not remove temporary file: %s",
                    temp_path
                )
