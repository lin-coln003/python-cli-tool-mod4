
import json
from pathlib import Path

import pytest

from utils.storage import load_data, save_data


class TestLoadData:
    def test_load_existing_json_file(self, tmp_path):
        file_path = tmp_path / "users.json"
        expected_data = [
            {"id": "user-1", "name": "Alex"},
            {"id": "user-2", "name": "John"}
        ]

        file_path.write_text(json.dumps(expected_data), encoding="utf-8")

        result = load_data(file_path)

        assert result == expected_data

    def test_load_missing_file(self, tmp_path):
        file_path = tmp_path / "missing.json"

        result = load_data(file_path)

        assert result == []

    def test_load_empty_file(self, tmp_path):
        file_path = tmp_path / "empty.json"
        file_path.write_text("", encoding="utf-8")

        result = load_data(file_path)

        assert result == []

    def test_load_corrupted_json(self, tmp_path):
        file_path = tmp_path / "broken.json"
        file_path.write_text("{invalid json", encoding="utf-8")

        with pytest.raises(json.JSONDecodeError):
            load_data(file_path)

    def test_load_json_that_is_not_a_list(self, tmp_path):
        file_path = tmp_path / "object.json"
        file_path.write_text('{"name": "Alex"}', encoding="utf-8")

        with pytest.raises(
            ValueError,
            match="JSON data must contain a list"
        ):
            load_data(file_path)

    def test_load_file_access_error(self, tmp_path, monkeypatch):
        file_path = tmp_path / "users.json"
        file_path.write_text("[]", encoding="utf-8")

        def raise_permission_error(*args, **kwargs):
            raise PermissionError("Permission denied")

        monkeypatch.setattr(Path, "open", raise_permission_error)

        with pytest.raises(PermissionError, match="Permission denied"):
            load_data(file_path)


class TestSaveData:
    def test_save_json_data(self, tmp_path):
        file_path = tmp_path / "users.json"
        data = [{"id": "user-1", "name": "Alex"}]

        save_data(file_path, data)

        assert file_path.exists()

        saved_data = json.loads(file_path.read_text(encoding="utf-8"))
        assert saved_data == data

    def test_save_empty_list(self, tmp_path):
        file_path = tmp_path / "empty.json"

        save_data(file_path, [])

        assert load_data(file_path) == []

    def test_save_creates_parent_directories(self, tmp_path):
        file_path = tmp_path / "nested" / "data" / "users.json"
        data = [{"id": "user-1", "name": "Alex"}]

        save_data(file_path, data)

        assert file_path.exists()
        assert load_data(file_path) == data

    def test_save_overwrites_existing_data(self, tmp_path):
        file_path = tmp_path / "users.json"

        save_data(file_path, [{"name": "Alex"}])
        save_data(file_path, [{"name": "John"}])

        assert load_data(file_path) == [{"name": "John"}]

    
    def test_save_file_access_error(self, tmp_path, monkeypatch):
        file_path = tmp_path / "users.json"

        def raise_permission_error(*args, **kwargs):
            raise PermissionError("Permission denied")

        monkeypatch.setattr(
            "utils.storage.tempfile.NamedTemporaryFile",
            raise_permission_error
        )

        with pytest.raises(PermissionError, match="Permission denied"):
            save_data(file_path, [{"name": "Alex"}])

