from datetime import datetime, timezone

from analytics.serialization import serialize_analysis
from models.status_statistics import StatusStatistics
from models.status_interval import StatusInterval
from models.time_in_status import TimeInStatusResult


def test_nested_dataclass_serialization():
    result = TimeInStatusResult(
        project_id=28,
        working_days_only=False,
        workitem_count=10,
        excluded_count=0,
        statistics={"In Progress": StatusStatistics("In Progress", 10, 4.0, 3.5, 6.0)},
        total_duration=StatusStatistics("Total duration", 10, 4.0, 3.5, 6.0)
    )

    output = serialize_analysis(result)

    assert output["projectId"] == 28
    assert output["workingDaysOnly"] is False
    assert output["workitemCount"] == 10
    assert output["totalDuration"]["workitemCount"] == 10
    assert output["totalDuration"]["mean"] == 4.0
    assert output["totalDuration"]["p50"] == 3.5
    assert output["totalDuration"]["p85"] == 6.0


def test_datetime_serialization():
    start = datetime(2026, 1, 1, tzinfo=timezone.utc)
    interval = StatusInterval("In Progress", start, None)

    output = serialize_analysis(interval)

    assert output == {
        "statusName": "In Progress",
        "startedAt": "2026-01-01T00:00:00+00:00",
        "endedAt": None
    }


def test_list_serialization():
    statistics = [StatusStatistics("To Do", 10, 2.0, 2.0, 3.0)]

    output = serialize_analysis(statistics)

    assert output[0]["statusName"] == "To Do"
    assert output[0]["workitemCount"] == 10