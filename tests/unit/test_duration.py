from datetime import datetime, timezone

import pytest

from analytics.duration import calculate_duration


MONDAY = datetime(2026, 1, 5, 12, tzinfo=timezone.utc)
FRIDAY = datetime(2026, 1, 9, 12, tzinfo=timezone.utc)
SATURDAY = datetime(2026, 1, 10, 12, tzinfo=timezone.utc)
SUNDAY = datetime(2026, 1, 11, 12, tzinfo=timezone.utc)
NEXT_MONDAY = datetime(2026, 1, 12, 12, tzinfo=timezone.utc)


def test_calendar_days():
    assert calculate_duration(FRIDAY, NEXT_MONDAY) == pytest.approx(3.0)


def test_working_days_without_weekend():
    assert calculate_duration(MONDAY, FRIDAY, True) == pytest.approx(4.0)


def test_working_days_across_weekend():
    assert calculate_duration(FRIDAY, NEXT_MONDAY, True) == pytest.approx(1.0)


def test_weekend_only():
    assert calculate_duration(SATURDAY, SUNDAY, True) == pytest.approx(0.0)


def test_partial_working_day():
    assert calculate_duration(FRIDAY, SATURDAY, True) == pytest.approx(0.5)


def test_end_before_start():
    with pytest.raises(ValueError):
        calculate_duration(FRIDAY, MONDAY)