
from utils.storage import JsonStorage


def test_missing_file_returns_empty_list(tmp_path):
    storage = JsonStorage(tmp_path)

    assert storage.load("users") == []


def test_save_and_load_json(tmp_path):
    storage = JsonStorage(tmp_path)

    records = [
        {"id": 1, "name": "Alex"}
    ]

    storage.save("users", records)

    assert storage.load("users") == records


def test_invalid_json_raises_error(tmp_path):
    file_path = tmp_path / "users.json"
    file_path.write_text("{invalid", encoding="utf-8")

    storage = JsonStorage(tmp_path)

    try:
        storage.load("users")
    except ValueError as error:
        assert "Invalid JSON" in str(error)
    else:
        assert False, "Expected ValueError"
