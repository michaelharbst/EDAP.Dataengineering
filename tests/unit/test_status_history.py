from datetime import datetime, timedelta, timezone

from analytics.status_history import reconstruct_status_intervals
from models.change_event_data import ChangeEventData


START = datetime(2026, 1, 1, tzinfo=timezone.utc)


def create_event(day: float, from_status: str, to_status: str) -> ChangeEventData:
    return ChangeEventData(
        jira_issue_id="TEST-1",
        jira_changelog_id=str(day),
        change_index=0,
        changed_at=START + timedelta(days=day),
        field_id="status",
        field_name="status",
        from_value_id=None,
        from_value=from_status,
        to_value_id=None,
        to_value=to_status
    )


def test_normal_status_history():
    events = [
        create_event(3, "To Do", "In Progress"),
        create_event(7, "In Progress", "In Review"),
        create_event(9, "In Review", "Done")
    ]

    intervals = reconstruct_status_intervals(START, "Done", events)

    assert len(intervals) == 4

    assert [i.status_name for i in intervals] == [
        "To Do", "In Progress", "In Review", "Done"
    ]

    assert intervals[0].started_at == START
    assert intervals[0].ended_at == START + timedelta(days=3)
    assert intervals[-1].ended_at is None


def test_repeated_status_visits():
    events = [
        create_event(2, "To Do", "In Progress"),
        create_event(5, "In Progress", "In Review"),
        create_event(6, "In Review", "In Progress"),
        create_event(9, "In Progress", "Done")
    ]

    intervals = reconstruct_status_intervals(START, "Done", events)

    assert [i.status_name for i in intervals] == [
        "To Do", "In Progress", "In Review", "In Progress", "Done"
    ]


def test_work_item_without_status_changes():
    intervals = reconstruct_status_intervals(START, "To Do", [])

    assert len(intervals) == 1
    assert intervals[0].status_name == "To Do"
    assert intervals[0].started_at == START
    assert intervals[0].ended_at is None


def test_unsorted_events():
    events = [
        create_event(7, "In Progress", "Done"),
        create_event(3, "To Do", "In Progress")
    ]

    intervals = reconstruct_status_intervals(START, "Done", events)

    assert [i.status_name for i in intervals] == [
        "To Do", "In Progress", "Done"
    ]


def test_short_status_interval():
    events = [
        create_event(2, "To Do", "In Progress"),
        create_event(5, "In Progress", "In Review"),
        create_event(5 + 10 / 1440, "In Review", "Done")
    ]

    intervals = reconstruct_status_intervals(START, "Done", events)

    review = intervals[2]

    assert review.ended_at is not None
    assert review.ended_at - review.started_at == timedelta(minutes=10)