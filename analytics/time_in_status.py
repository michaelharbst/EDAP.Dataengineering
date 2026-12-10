from collections import defaultdict
from datetime import datetime
from statistics import mean

from analytics.duration import calculate_duration
from analytics.percentiles import calculate_percentile
from models.status_interval import StatusInterval
from models.status_statistics import StatusStatistics


def calculate_time_in_status(
        intervals: list[StatusInterval],
        observation_at: datetime,
        working_days_only: bool = False
) -> dict[str, float]:

    totals: dict[str, float] = {}

    for interval in intervals:

        if interval.ended_at is None and interval.status_name == "Done":
            continue

        ended_at = interval.ended_at or observation_at

        duration = calculate_duration(
            interval.started_at,
            ended_at,
            working_days_only
        )

        totals[interval.status_name] = (
            totals.get(interval.status_name, 0.0) + duration
        )

    return totals

def aggregate_time_in_status(
        work_items: list[dict[str, float]]
) -> dict[str, StatusStatistics]:

    durations_by_status: dict[str, list[float]] = defaultdict(list)

    for work_item in work_items:
        for status, duration in work_item.items():
            durations_by_status[status].append(duration)

    result: dict[str, StatusStatistics] = {}

    for status, durations in durations_by_status.items():

        result[status] = StatusStatistics(
            status_name=status,
            workitem_count=len(durations),
            mean=mean(durations),
            p50=calculate_percentile(durations, 50),
            p85=calculate_percentile(durations, 85)
        )

    return result