from datetime import datetime, timedelta, timezone

import pytest

from analytics.cycle_time import calculate_cycle_time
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


def test_calculate_cycle_time():
    events = [
        create_event(3, "To Do", "In Progress"),
        create_event(7, "In Progress", "In Review"),
        create_event(8.5, "In Review", "Done")
    ]

    assert calculate_cycle_time(events, "Done") == pytest.approx(5.5)


def test_open_work_item_has_no_cycle_time():
    events = [
        create_event(3, "To Do", "In Progress")
    ]

    assert calculate_cycle_time(events, "In Progress") is None


def test_missing_start_has_no_cycle_time():
    events = [
        create_event(8, "To Do", "Done")
    ]

    assert calculate_cycle_time(events, "Done") is None


def test_reopened_work_item():
    events = [
        create_event(1, "To Do", "In Progress"),
        create_event(4, "In Progress", "Done"),
        create_event(6, "Done", "In Progress"),
        create_event(9, "In Progress", "Done")
    ]

    assert calculate_cycle_time(events, "Done") == pytest.approx(8.0)

def test_cycle_time_working_days_only():
    events = [
        create_event(1.5, "To Do", "In Progress"),
        create_event(4.5, "In Progress", "Done")
    ]

    assert calculate_cycle_time(
        events, "Done", working_days_only=True
    ) == pytest.approx(1.0)

def test_include_to_do():
    events = [
        create_event(2, "Backlog", "To Do"),
        create_event(5, "To Do", "In Progress"),
        create_event(9, "In Progress", "Done")
    ]

    assert calculate_cycle_time(
        events, "Done", START, measurement="todo"
    ) == pytest.approx(7.0)


def test_created_in_to_do():
    events = [
        create_event(3, "To Do", "In Progress"),
        create_event(8, "In Progress", "Done")
    ]

    assert calculate_cycle_time(
        events, "Done", START, measurement="todo"
    ) == pytest.approx(8.0)


def test_include_backlog():
    events = [
        create_event(2, "Backlog", "To Do"),
        create_event(5, "To Do", "In Progress"),
        create_event(9, "In Progress", "Done")
    ]

    assert calculate_cycle_time(
        events, "Done", START, measurement="backlog"
    ) == pytest.approx(9.0)


def test_rework_time():
    events = [
        create_event(1, "To Do", "In Progress"),
        create_event(4, "In Progress", "Done"),
        create_event(6, "Done", "In Progress"),
        create_event(9, "In Progress", "Done")
    ]

    assert calculate_cycle_time(
        events, "Done", measurement="rework"
    ) == pytest.approx(3.0)


def test_no_rework():
    events = [
        create_event(1, "To Do", "In Progress"),
        create_event(4, "In Progress", "Done")
    ]

    assert calculate_cycle_time(
        events, "Done", measurement="rework"
    ) is None