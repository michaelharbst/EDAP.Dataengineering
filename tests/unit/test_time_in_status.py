from datetime import datetime, timedelta, timezone

import pytest

from analytics.time_in_status import calculate_time_in_status
from models.status_interval import StatusInterval


START = datetime(2026, 1, 1, tzinfo=timezone.utc)


def create_interval(status: str, start: float, end: float | None) -> StatusInterval:
    return StatusInterval(
        status_name=status,
        started_at=START + timedelta(days=start),
        ended_at=START + timedelta(days=end) if end is not None else None
    )


def test_normal_time_in_status():
    intervals = [
        create_interval("To Do", 0, 2),
        create_interval("In Progress", 2, 6),
        create_interval("In Review", 6, 7),
        create_interval("Done", 7, None)
    ]

    result = calculate_time_in_status(intervals, START + timedelta(days=10))

    assert result == {
        "To Do": 2.0,
        "In Progress": 4.0,
        "In Review": 1.0
    }


def test_repeated_status_visits():
    intervals = [
        create_interval("In Progress", 0, 3),
        create_interval("In Review", 3, 4),
        create_interval("In Progress", 4, 8),
        create_interval("Done", 8, None)
    ]

    result = calculate_time_in_status(intervals, START + timedelta(days=10))

    assert result["In Progress"] == 7.0
    assert result["In Review"] == 1.0


def test_open_work_item():
    intervals = [
        create_interval("To Do", 0, 2),
        create_interval("In Progress", 2, None)
    ]

    result = calculate_time_in_status(intervals, START + timedelta(days=5))

    assert result["In Progress"] == 3.0


def test_working_days_only():
    intervals = [
        create_interval("In Progress", 0, 5)
    ]

    result = calculate_time_in_status(
        intervals, START + timedelta(days=5), working_days_only=True
    )

    assert result["In Progress"] == 3.0


def test_short_review_duration():
    intervals = [
        create_interval("In Review", 0, 10 / 1440)
    ]

    result = calculate_time_in_status(intervals, START + timedelta(days=1))

    assert result["In Review"] == pytest.approx(10 / 1440)


def test_reopened_work_item():
    intervals = [
        create_interval("In Progress", 0, 3),
        create_interval("Done", 3, 5),
        create_interval("In Progress", 5, 6),
        create_interval("Done", 6, None)
    ]

    result = calculate_time_in_status(intervals, START + timedelta(days=10))

    assert result["Done"] == 2.0
    assert result["In Progress"] == 4.0


def test_skipped_status():
    intervals = [
        create_interval("To Do", 0, 2),
        create_interval("In Progress", 2, 5),
        create_interval("Done", 5, None)
    ]

    result = calculate_time_in_status(intervals, START + timedelta(days=10))

    assert "In Review" not in result