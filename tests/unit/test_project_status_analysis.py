from datetime import datetime, timedelta, timezone

import pytest

from analytics.project_analysis import (
    analyze_individual_time_in_status,
    analyze_project_time_in_status,
    analyze_project_conformance
)
from models.expected_workflow import ExpectedWorkflow
from models.work_item_data import WorkItemData
from models.change_event_data import ChangeEventData


START = datetime(2026, 1, 1, tzinfo=timezone.utc)


def create_work_item(key: str, status: str) -> WorkItemData:
    return WorkItemData(
        jira_issue_id=key,
        jira_issue_key=key,
        jira_project_id="TEST",
        summary="Test work item",
        issue_type="Story",
        status_id=f"status-{status}",
        status_name=status,
        resolution_id=None,
        resolution_name=None,
        priority="Medium",
        created_at=START,
        updated_at=START + timedelta(days=10),
        resolved_at=None,
        story_points=None
    )


def create_event(key: str, day: int, from_status: str, to_status: str) -> ChangeEventData:
    return ChangeEventData(
        jira_issue_id=key,
        jira_changelog_id=f"{key}-{day}",
        change_index=0,
        changed_at=START + timedelta(days=day),
        field_id="status",
        field_name="status",
        from_value_id=None,
        from_value=from_status,
        to_value_id=None,
        to_value=to_status
    )


@pytest.fixture
def project_data():
    work_items = [
        create_work_item("TEST-1", "Done"),
        create_work_item("TEST-2", "Done"),
        create_work_item("TEST-3", "In Progress")
    ]

    events = [
        create_event("TEST-1", 2, "To Do", "In Progress"),
        create_event("TEST-1", 6, "In Progress", "In Review"),
        create_event("TEST-1", 7, "In Review", "Done"),

        create_event("TEST-2", 4, "To Do", "In Progress"),
        create_event("TEST-2", 10, "In Progress", "Done"),

        create_event("TEST-3", 3, "To Do", "In Progress")
    ]

    return work_items, events

def test_project_time_in_status(project_data):
    work_items, events = project_data

    result = analyze_project_time_in_status(
        28, work_items, events, START + timedelta(days=10), completion_filter="all"
    )

    assert result.workitem_count == 3
    assert result.excluded_count == 0
    assert result.statistics["To Do"].p50 == 3.0
    assert result.statistics["In Progress"].p50 == 6.0
    assert result.statistics["In Review"].workitem_count == 1


def test_project_conformance(project_data):
    work_items, events = project_data

    workflow = ExpectedWorkflow([
        "To Do", "In Progress", "In Review", "Done"
    ])

    result = analyze_project_conformance(
        28, work_items, events, workflow
    )

    assert result.workitem_count == 3
    assert result.compliant_count == 1
    assert result.incomplete_count == 1
    assert result.deviation_count == 1
    assert result.reopened_count == 0


def test_inconsistent_history_is_excluded():
    work_items = [
        create_work_item("TEST-1", "Done")
    ]

    events = [
        create_event("TEST-1", 2, "To Do", "In Progress")
    ]

    result = analyze_project_time_in_status(
        28, work_items, events, START + timedelta(days=10)
    )

    assert result.workitem_count == 0
    assert result.excluded_count == 1


def test_reopened_only_filter(project_data):
    work_items, events = project_data

    events = events + [
    create_event("TEST-1", 8, "Done", "In Progress"),
    create_event("TEST-1", 9, "In Progress", "Done")
]

    result = analyze_project_time_in_status(
        28, work_items, events,
        START + timedelta(days=10),
        reopened_only=True
    )

    assert result.workitem_count == 1
    assert result.statistics["In Progress"].p50 == 5.0
    assert result.statistics["Done"].p50 == 1.0

def test_individual_time_in_status(project_data):
    work_items, events = project_data

    result = analyze_individual_time_in_status(
        work_items[0],
        events,
        START + timedelta(days=10)
    )

    assert result.key == "TEST-1"
    assert result.reopened is False
    assert len(result.intervals) == 4
    assert result.summary == "Test work item"

    assert result.totals == {
        "To Do": 2.0,
        "In Progress": 4.0,
        "In Review": 1.0
    }

@pytest.mark.parametrize("completion_filter, expected_count, expected_median", [
    ("completed", 2, 5.0),
    ("all", 3, 6.0),
    ("open", 1, 7.0)
])
def test_completion_filter(project_data, completion_filter, expected_count, expected_median):
    work_items, events = project_data

    result = analyze_project_time_in_status(
        28, work_items, events, START + timedelta(days=10),
        completion_filter=completion_filter
    )

    assert result.workitem_count == expected_count
    assert result.excluded_count == 0
    assert result.statistics["In Progress"].p50 == expected_median

def test_completion_filter_defaults_to_completed(project_data):
    work_items, events = project_data

    result = analyze_project_time_in_status(
        28, work_items, events, START + timedelta(days=10)
    )

    assert result.workitem_count == 2
    assert result.statistics["In Progress"].p50 == 5.0

def test_total_process_duration_statistics(project_data):
    work_items, events = project_data

    result = analyze_project_time_in_status(
        28, work_items, events, START + timedelta(days=10),
        completion_filter="completed"
    )

    assert result.total_duration.workitem_count == 2
    assert result.total_duration.mean == 8.5
    assert result.total_duration.p50 == 8.5
    assert result.total_duration.p85 == pytest.approx(9.55)