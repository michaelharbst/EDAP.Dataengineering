from datetime import datetime, timezone

import pytest
from typing import Any
from transform.validation import optional_datetime, optional_dict, optional_raw_string, optional_string, require_datetime, require_dict, require_dict_list, require_dict_list, require_string


def test_require_string_valid() -> None:
    assert require_string({"name": "Jira Cloud"}, "name") == "Jira Cloud"


@pytest.mark.parametrize("value", [123, "", "   ", None, True, [], {}])
def test_require_string_invalid(value: Any) -> None:
    with pytest.raises(ValueError):
        require_string({"name": value}, "name")


def test_require_string_missing() -> None:
    with pytest.raises(ValueError):
        require_string({}, "name")

@pytest.mark.parametrize("value, expected", [
    ("High", "High"),
    ("Medium", "Medium"),
    (None, None)
])
def test_optional_string_valid(value: str | None, expected: str | None) -> None:
    assert optional_string({"priority": value}, "priority") == expected


@pytest.mark.parametrize("value", [123, "", "   ", True, [], {}])
def test_optional_string_invalid(value: Any) -> None:
    with pytest.raises(ValueError):
        optional_string({"priority": value}, "priority")


def test_optional_string_missing() -> None:
    assert optional_string({}, "priority") is None

@pytest.mark.parametrize("value", [{}, {"id": "10000"}, {"name": "Jira", "active": True}])
def test_require_dict_valid(value: dict[str, Any]) -> None:
    assert require_dict({"field": value}, "field") == value


@pytest.mark.parametrize("value", [None, 123, "text", [], True])
def test_require_dict_invalid(value: Any) -> None:
    with pytest.raises(ValueError):
        require_dict({"field": value}, "field")


def test_require_dict_missing() -> None:
    with pytest.raises(ValueError):
        require_dict({}, "field")


@pytest.mark.parametrize("value", [None, {}, {"id": "10000"}])
def test_optional_dict_valid(value: dict[str, Any] | None) -> None:
    assert optional_dict({"field": value}, "field") == value


@pytest.mark.parametrize("value", [123, "text", [], True])
def test_optional_dict_invalid(value: Any) -> None:
    with pytest.raises(ValueError):
        optional_dict({"field": value}, "field")


def test_optional_dict_missing() -> None:
    assert optional_dict({}, "field") is None

@pytest.mark.parametrize("value", [
    "2026-12-03T13:00:00+0100",
    "2026-12-03T12:00:00Z",
    "2026-12-03T14:00:00+02:00",
    "2026-12-03T07:00:00-05:00"
])
def test_require_datetime_valid(value: str) -> None:
    result = require_datetime({"created": value}, "created")
    assert result == datetime(2026, 12, 3, 12, 0, tzinfo=timezone.utc)
    assert result.tzinfo == timezone.utc


@pytest.mark.parametrize("value", [
    None, 123, "", "invalid",
    "2026-12-03T12:00:00",
    "2026-02-30T12:00:00Z"
])
def test_require_datetime_invalid(value: Any) -> None:
    with pytest.raises(ValueError):
        require_datetime({"created": value}, "created")


def test_require_datetime_missing() -> None:
    with pytest.raises(ValueError):
        require_datetime({}, "created")


@pytest.mark.parametrize("data", [{}, {"resolved": None}])
def test_optional_datetime_none(data: dict[str, Any]) -> None:
    assert optional_datetime(data, "resolved") is None


def test_optional_datetime_valid() -> None:
    result = optional_datetime({"resolved": "2026-12-03T13:00:00+0100"}, "resolved")
    assert result == datetime(2026, 12, 3, 12, 0, tzinfo=timezone.utc)


@pytest.mark.parametrize("value", ["invalid", 123, "", "2026-12-03T12:00:00"])
def test_optional_datetime_invalid(value: Any) -> None:
    with pytest.raises(ValueError):
        optional_datetime({"resolved": value}, "resolved")


@pytest.mark.parametrize("value", [
    [],
    [{}],
    [{"id": "10000"}],
    [{"id": "10000"}, {"id": "10001"}]
])
def test_require_dict_list_valid(value: list[dict[str, Any]]) -> None:
    assert require_dict_list({"items": value}, "items") == value


@pytest.mark.parametrize("value", [
    None, {}, 123, "text",
    [123],
    ["text"],
    [None],
    [{"id": "10000"}, 123],
    [[]]
])
def test_require_dict_list_invalid(value: Any) -> None:
    with pytest.raises(ValueError):
        require_dict_list({"items": value}, "items")


def test_require_dict_list_missing() -> None:
    with pytest.raises(ValueError):
        require_dict_list({}, "items")

@pytest.mark.parametrize("value", [
    None, "", "   ", "High", "10000", "  Original value  ", "Line 1\nLine 2"
])
def test_optional_raw_string_valid(value: str | None) -> None:
    assert optional_raw_string({"field": value}, "field") == value


@pytest.mark.parametrize("value", [123, 1.5, True, [], {}])
def test_optional_raw_string_invalid(value: Any) -> None:
    with pytest.raises(ValueError):
        optional_raw_string({"field": value}, "field")


def test_optional_raw_string_missing() -> None:
    assert optional_raw_string({}, "field") is None