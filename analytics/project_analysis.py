from collections import defaultdict

from analytics.cycle_time import calculate_cycle_time, MeasurementType
from analytics.percentiles import calculate_percentile
from models.work_item_data import WorkItemData
from models.change_event_data import ChangeEventData
from models.cycle_time_result import CycleTimePoint, CycleTimeResult


def analyze_project(
        project_id: int,
        work_items: list[WorkItemData],
        change_events: list[ChangeEventData],
        measurement: MeasurementType = "cycle",
        working_days_only: bool = False
) -> CycleTimeResult:

    events_by_item: dict[str, list[ChangeEventData]] = defaultdict(list)

    for event in change_events:
        events_by_item[event.jira_issue_id].append(event)

    points: list[CycleTimePoint] = []

    for item in work_items:
        events = events_by_item[item.jira_issue_id]

        duration = calculate_cycle_time(
            events,
            item.status_name,
            item.created_at,
            measurement,
            working_days_only
        )

        if duration is None:
            continue

        completed_at = max(
            event.changed_at for event in events
            if event.field_name == "status"
            and event.to_value == "Done"
        )

        points.append(CycleTimePoint(
            key=item.jira_issue_key,
            completed_at=completed_at,
            duration=duration
        ))

    points.sort(key=lambda point: point.completed_at)

    values = [point.duration for point in points]

    return CycleTimeResult(
        project_id=project_id,
        measurement=measurement,
        working_days_only=working_days_only,
        sample_count=len(points),
        p50=calculate_percentile(values, 50),
        p85=calculate_percentile(values, 85),
        points=points
    )