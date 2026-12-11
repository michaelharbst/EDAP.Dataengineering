from collections import defaultdict
from datetime import datetime
from statistics import mean
from typing import Literal

from analytics.cycle_time import calculate_cycle_time, MeasurementType
from analytics.percentiles import calculate_percentile
from analytics.process_conformance import evaluate_conformance, is_reopened
from analytics.status_history import reconstruct_status_intervals
from analytics.time_in_status import aggregate_time_in_status, calculate_time_in_status
from models.expected_workflow import ExpectedWorkflow
from models.process_conformance_result import ProcessConformanceResult, WorkItemConformanceResult
from models.status_statistics import StatusStatistics
from models.status_statistics import StatusStatistics
from models.time_in_status import IndividualTimeInStatusResult, TimeInStatusResult
from models.work_item_analysis import WorkItemAnalysis
from models.work_item_data import WorkItemData
from models.change_event_data import ChangeEventData
from models.cycle_time_result import CycleTimePoint, CycleTimeResult

CompletionFilter = Literal["completed", "all", "open"]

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

def reconstruct_project_history(
        work_items: list[WorkItemData],
        change_events: list[ChangeEventData],
        final_status: str = "Done"
) -> tuple[list[WorkItemAnalysis], int]:

    events_by_issue: dict[str, list[ChangeEventData]] = defaultdict(list)

    for event in change_events:
        events_by_issue[event.jira_issue_id].append(event)

    results: list[WorkItemAnalysis] = []
    excluded_count = 0

    for item in work_items:
        try:
            intervals = reconstruct_status_intervals(
                item.created_at,
                item.status_name,
                events_by_issue[item.jira_issue_id]
            )

            results.append(WorkItemAnalysis(
                key=item.jira_issue_key,
                current_status=item.status_name,
                intervals=intervals,
                reopened=is_reopened(intervals, final_status)
            ))

        except ValueError:
            excluded_count += 1

    return results, excluded_count

def analyze_project_time_in_status(
        project_id: int,
        work_items: list[WorkItemData],
        change_events: list[ChangeEventData],
        observation_at: datetime,
        working_days_only: bool = False,
        reopened_only: bool = False,
        completion_filter: CompletionFilter = "completed"
) -> TimeInStatusResult:

    histories, excluded_count = reconstruct_project_history(
        work_items, change_events
    )

    totals: list[dict[str, float]] = []

    for history in histories:

        if completion_filter == "completed" and history.current_status != "Done":
            continue

        if completion_filter == "open" and history.current_status == "Done":
            continue

        if reopened_only and not history.reopened:
            continue

        try:
            totals.append(calculate_time_in_status(
                history.intervals,
                observation_at,
                working_days_only
            ))
        except ValueError:
            excluded_count += 1

    total_durations: list[float] = [
        sum(duration for status, duration in item.items() if status != "Done")
        for item in totals
    ]

    total_duration = StatusStatistics(
        status_name="Total duration",
        workitem_count=len(total_durations),
        mean=mean(total_durations) if total_durations else None,
        p50=calculate_percentile(total_durations, 50),
        p85=calculate_percentile(total_durations, 85)
    )

    return TimeInStatusResult(
        project_id=project_id,
        working_days_only=working_days_only,
        workitem_count=len(totals),
        excluded_count=excluded_count,
        statistics=aggregate_time_in_status(totals),
        total_duration=total_duration
    )

def analyze_project_conformance(
        project_id: int,
        work_items: list[WorkItemData],
        change_events: list[ChangeEventData],
        workflow: ExpectedWorkflow
) -> ProcessConformanceResult:

    histories, excluded_count = reconstruct_project_history(
        work_items,
        change_events,
        workflow.final_status
    )

    results: list[WorkItemConformanceResult] = []

    for history in histories:

        result = evaluate_conformance(
            history.intervals,
            workflow
        )

        results.append(WorkItemConformanceResult(
            key=history.key,
            observed_statuses=[
                interval.status_name
                for interval in history.intervals
            ],
            result=result,
            reopened=history.reopened
        ))

    return ProcessConformanceResult(
        project_id=project_id,
        expected_statuses=workflow.statuses,
        workitem_count=len(results),
        excluded_count=excluded_count,
        compliant_count=sum(r.result == "compliant" for r in results),
        incomplete_count=sum(r.result == "incomplete" for r in results),
        deviation_count=sum(r.result == "deviation" for r in results),
        reopened_count=sum(r.reopened for r in results),
        work_items=results
    )

def analyze_individual_time_in_status(
        work_item: WorkItemData,
        change_events: list[ChangeEventData],
        observation_at: datetime,
        working_days_only: bool = False
) -> IndividualTimeInStatusResult:

    events = [
        event for event in change_events
        if event.jira_issue_id == work_item.jira_issue_id
    ]

    intervals = reconstruct_status_intervals(
        work_item.created_at,
        work_item.status_name,
        events
    )

    totals = calculate_time_in_status(
        intervals,
        observation_at,
        working_days_only
    )

    return IndividualTimeInStatusResult(
        key=work_item.jira_issue_key,
        summary=work_item.summary,
        reopened=is_reopened(intervals),
        intervals=intervals,
        totals=totals
    )