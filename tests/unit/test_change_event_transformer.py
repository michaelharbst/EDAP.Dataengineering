import pytest
from typing import Any
from datetime import datetime, timezone
from models.change_event_data import ChangeEventData
from transform.change_event_transformer import transform_change_entry


@pytest.fixture
def raw_change_entry() -> dict[str, Any]:
    return {
        "id": "10001",
        "created": "2026-12-03T13:00:00+0100",
        "items": [
            {
                "field": "status",
                "fieldId": "status",
                "from": "10000",
                "fromString": "To Do",
                "to": "10001",
                "toString": "In Progress"
            },
            {
                "field": "priority",
                "fieldId": "priority",
                "from": "3",
                "fromString": "Medium",
                "to": "2",
                "toString": "High"
            }
        ]
    }

def test_transform_change_entry_valid(raw_change_entry: dict[str, Any]) -> None:
    changed_at = datetime(2026, 12, 3, 12, 0, tzinfo=timezone.utc)

    expected = [
        ChangeEventData(
            jira_issue_id="10000", jira_changelog_id="10001",
            change_index=0, changed_at=changed_at,
            field_id="status", field_name="status",
            from_value_id="10000", from_value="To Do",
            to_value_id="10001", to_value="In Progress"
        ),
        ChangeEventData(
            jira_issue_id="10000", jira_changelog_id="10001",
            change_index=1, changed_at=changed_at,
            field_id="priority", field_name="priority",
            from_value_id="3", from_value="Medium",
            to_value_id="2", to_value="High"
        )
    ]

    assert transform_change_entry("10000", raw_change_entry) == expected

@pytest.mark.parametrize("count", [0, 1, 2, 5, 10])
def test_transform_change_entry_count(raw_change_entry: dict[str, Any], count: int) -> None:
    item = raw_change_entry["items"][0]
    raw_change_entry["items"] = [item.copy() for _ in range(count)]

    result = transform_change_entry("10000", raw_change_entry)

    assert len(result) == count
    assert [event.change_index for event in result] == list(range(count))

def test_transform_change_entry_nullable_fields(raw_change_entry: dict[str, Any]) -> None:
    item = raw_change_entry["items"][0]

    for field in ["fieldId", "from", "fromString", "to", "toString"]:
        item[field] = None

    result = transform_change_entry("10000", raw_change_entry)[0]

    assert result.field_id is None
    assert result.from_value_id is None
    assert result.from_value is None
    assert result.to_value_id is None
    assert result.to_value is None

@pytest.mark.parametrize("value", [None, "", "   ", "Original value", "  Text  ", "Line 1\nLine 2"])
def test_transform_change_entry_preserves_values(raw_change_entry: dict[str, Any],
                                                value: str | None) -> None:
    raw_change_entry["items"][0]["fromString"] = value
    raw_change_entry["items"][0]["toString"] = value

    result = transform_change_entry("10000", raw_change_entry)[0]

    assert result.from_value == value
    assert result.to_value == value

@pytest.mark.parametrize("field", ["id", "created", "items"])
def test_transform_change_entry_missing_field(raw_change_entry: dict[str, Any], field: str) -> None:
    del raw_change_entry[field]

    with pytest.raises(ValueError):
        transform_change_entry("10000", raw_change_entry)


def test_transform_change_entry_missing_field_name(raw_change_entry: dict[str, Any]) -> None:
    del raw_change_entry["items"][0]["field"]

    with pytest.raises(ValueError):
        transform_change_entry("10000", raw_change_entry)


@pytest.mark.parametrize("value", [123, True, [], {}])
def test_transform_change_entry_invalid_value(raw_change_entry: dict[str, Any], value: Any) -> None:
    raw_change_entry["items"][0]["fromString"] = value

    with pytest.raises(ValueError):
        transform_change_entry("10000", raw_change_entry)

