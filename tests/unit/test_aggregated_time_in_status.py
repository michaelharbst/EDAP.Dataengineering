import pytest

from analytics.time_in_status import aggregate_time_in_status


def test_normal_aggregation():
    work_items = [
        {"To Do": 2.0, "In Progress": 4.0},
        {"To Do": 4.0, "In Progress": 6.0},
        {"To Do": 6.0, "In Progress": 8.0}
    ]

    result = aggregate_time_in_status(work_items)

    assert result["To Do"].workitem_count == 3
    assert result["To Do"].mean == 4.0
    assert result["To Do"].p50 == 4.0
    assert result["To Do"].p85 == pytest.approx(5.4)
    assert result["In Progress"].p50 == 6.0


def test_skipped_status():
    work_items = [
        {"In Progress": 4.0, "In Review": 2.0},
        {"In Progress": 6.0},
        {"In Progress": 8.0, "In Review": 4.0}
    ]

    result = aggregate_time_in_status(work_items)

    assert result["In Review"].workitem_count == 2
    assert result["In Review"].p50 == 3.0


def test_zero_duration():
    work_items = [
        {"In Review": 0.0},
        {"In Review": 2.0}
    ]

    result = aggregate_time_in_status(work_items)

    assert result["In Review"].workitem_count == 2
    assert result["In Review"].p50 == 1.0


def test_single_work_item():
    result = aggregate_time_in_status([
        {"In Progress": 4.0}
    ])

    assert result["In Progress"].workitem_count == 1
    assert result["In Progress"].mean == 4.0
    assert result["In Progress"].p50 == 4.0
    assert result["In Progress"].p85 == 4.0


def test_empty_input():
    assert aggregate_time_in_status([]) == {}


def test_short_durations():
    work_items = [
        {"In Review": 5 / 1440},
        {"In Review": 15 / 1440}
    ]

    result = aggregate_time_in_status(work_items)

    assert result["In Review"].p50 == pytest.approx(10 / 1440)