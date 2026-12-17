
import uuid

import pytest

from utils.validators import (
    validate_name,
    validate_title,
    validate_role,
    validate_status,
)
from utils.helpers import (
    generate_id,
    find_by_id,
    find_by_name,
    find_by_title,
)


class TestValidators:
    @pytest.mark.parametrize("name", ["Alex", "  Alex  "])
    def test_validate_name_accepts_valid_names(self, name):
        assert validate_name(name) == "Alex"

    @pytest.mark.parametrize("name", ["", "   ", None, 123])
    def test_validate_name_rejects_invalid_names(self, name):
        with pytest.raises(ValueError):
            validate_name(name)

    @pytest.mark.parametrize("title", ["CLI Tool", "  CLI Tool  "])
    def test_validate_title_accepts_valid_titles(self, title):
        assert validate_title(title) == "CLI Tool"

    @pytest.mark.parametrize("title", ["", "   ", None, 123])
    def test_validate_title_rejects_invalid_titles(self, title):
        with pytest.raises(ValueError):
            validate_title(title)

    @pytest.mark.parametrize("role", ["admin", "user"])
    def test_validate_role_accepts_valid_roles(self, role):
        assert validate_role(role) == role

    @pytest.mark.parametrize("role", ["guest", "", None, 123])
    def test_validate_role_rejects_invalid_roles(self, role):
        with pytest.raises(ValueError):
            validate_role(role)

    @pytest.mark.parametrize(
        "status",
        ["pending", "in_progress", "completed"]
    )
    def test_validate_status_accepts_valid_statuses(self, status):
        assert validate_status(status) == status

    @pytest.mark.parametrize("status", ["done", "", None, 123])
    def test_validate_status_rejects_invalid_statuses(self, status):
        with pytest.raises(ValueError):
            validate_status(status)


class TestHelpers:
    def test_generate_id_returns_valid_uuid(self):
        generated_id = generate_id()
        parsed_id = uuid.UUID(generated_id)

        assert str(parsed_id) == generated_id

    def test_generate_id_returns_unique_values(self):
        assert generate_id() != generate_id()

    def test_find_by_id_returns_matching_record(self):
        records = [
            {"id": "1", "name": "Alex"},
            {"id": "2", "name": "Sam"},
        ]

        assert find_by_id(records, "2") == records[1]

    def test_find_by_id_returns_none_when_missing(self):
        assert find_by_id([], "missing") is None

    def test_find_by_name_returns_matching_record(self):
        records = [
            {"id": "1", "name": "Alex"},
            {"id": "2", "name": "Sam"},
        ]

        assert find_by_name(records, "alex") == records[0]

    def test_find_by_name_returns_none_when_missing(self):
        assert find_by_name([], "Unknown") is None

    def test_find_by_title_returns_matching_record(self):
        records = [
            {"id": "1", "title": "CLI Tool"},
            {"id": "2", "title": "Web App"},
        ]

        assert find_by_title(records, "cli tool") == records[0]

    def test_find_by_title_returns_none_when_missing(self):
        assert find_by_title([], "Unknown") is None
