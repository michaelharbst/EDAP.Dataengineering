import pytest
from typing import Any
from datetime import datetime, timezone
from models.work_item_data import WorkItemData
from transform.work_item_transformer import transform_work_item


@pytest.fixture
def raw_work_item() -> dict[str, Any]:
    return {
        "id": "10000",
        "key": "SCRUM-1",
        "fields": {
            "project": {"id": "10001"},
            "summary": "Test work item",
            "issuetype": {"name": "Story"},
            "status": {"id": "10002", "name": "Done"},
            "resolution": {"id": "10000", "name": "Done"},
            "priority": {"name": "High"},
            "created": "2026-12-03T10:00:00+0100",
            "updated": "2026-12-03T12:00:00+0100",
            "resolutiondate": "2026-12-03T12:00:00+0100"
        }
    }

def test_transform_work_item_valid(raw_work_item: dict[str, Any]) -> None:
    expected = WorkItemData(
        jira_issue_id="10000",
        jira_issue_key="SCRUM-1",
        jira_project_id="10001",
        summary="Test work item",
        issue_type="Story",
        status_id="10002",
        status_name="Done",
        resolution_id="10000",
        resolution_name="Done",
        priority="High",
        created_at=datetime(2026, 12, 3, 9, 0, tzinfo=timezone.utc),
        updated_at=datetime(2026, 12, 3, 11, 0, tzinfo=timezone.utc),
        resolved_at=datetime(2026, 12, 3, 11, 0, tzinfo=timezone.utc),
        story_points=None
    )

    assert transform_work_item(raw_work_item) == expected

def test_transform_work_item_unresolved(raw_work_item: dict[str, Any]) -> None:
    raw_work_item["fields"]["resolution"] = None
    raw_work_item["fields"]["resolutiondate"] = None

    result = transform_work_item(raw_work_item)

    assert result.resolution_id is None
    assert result.resolution_name is None
    assert result.resolved_at is None


def test_transform_work_item_without_priority(raw_work_item: dict[str, Any]) -> None:
    raw_work_item["fields"]["priority"] = None

    assert transform_work_item(raw_work_item).priority is None

@pytest.mark.parametrize("field", ["id", "key", "fields"])
def test_transform_work_item_missing_root_field(raw_work_item: dict[str, Any], field: str) -> None:
    del raw_work_item[field]

    with pytest.raises(ValueError):
        transform_work_item(raw_work_item)


@pytest.mark.parametrize("field", [
    "project", "summary", "issuetype", "status", "created", "updated"
])
def test_transform_work_item_missing_field(raw_work_item: dict[str, Any], field: str) -> None:
    del raw_work_item["fields"][field]

    with pytest.raises(ValueError):
        transform_work_item(raw_work_item)

def test_transform_work_item_invalid_timestamp_order(raw_work_item: dict[str, Any]) -> None:
    raw_work_item["fields"]["updated"] = "2026-12-03T09:00:00+0100"

    with pytest.raises(ValueError):
        transform_work_item(raw_work_item)


def test_transform_work_item_equal_timestamps(raw_work_item: dict[str, Any]) -> None:
    raw_work_item["fields"]["updated"] = raw_work_item["fields"]["created"]

    result = transform_work_item(raw_work_item)

    assert result.created_at == result.updated_at

@pytest.mark.parametrize("issue_type", ["Story", "Task", "Bug", "Epic", "Sub-task"])
def test_transform_work_item_types(raw_work_item: dict[str, Any], issue_type: str) -> None:
    raw_work_item["fields"]["issuetype"]["name"] = issue_type

    assert transform_work_item(raw_work_item).issue_type == issue_type