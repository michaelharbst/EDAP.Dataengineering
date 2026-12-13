from datetime import datetime, timezone

from analytics.cycle_time import MeasurementType
from analytics.project_analysis import (
    analyze_project, analyze_project_time_in_status,
    analyze_individual_time_in_status, analyze_project_conformance, CompletionFilter
)
from database.db_client import DatabaseClient
from database.project_loader import read_work_items, read_change_events
from models.cycle_time_result import CycleTimeResult
from models.expected_workflow import ExpectedWorkflow
from models.time_in_status import TimeInStatusResult, IndividualTimeInStatusResult
from models.process_conformance_result import ProcessConformanceResult
from models.work_item_data import WorkItemData
from models.change_event_data import ChangeEventData


def load_project_data(db_client: DatabaseClient, project_id: int,
                      work_item_key: str | None = None
                      ) -> tuple[list[WorkItemData], list[ChangeEventData]]:

    connection = db_client.connect()

    try:
        work_items = read_work_items(connection, project_id, work_item_key)
        change_events = read_change_events(connection, project_id, work_item_key)

        return work_items, change_events

    finally:
        connection.close()


def run_project_analysis(db_client: DatabaseClient, project_id: int,
                         measurement: MeasurementType = "cycle",
                         working_days_only: bool = False) -> CycleTimeResult:

    work_items, change_events = load_project_data(db_client, project_id)

    return analyze_project(project_id, work_items, change_events, measurement, working_days_only)


def run_time_in_status_analysis(db_client: DatabaseClient, project_id: int,
                                working_days_only: bool = False,
                                reopened_only: bool = False,
                                completion_filter: CompletionFilter = "completed") -> TimeInStatusResult:

    work_items, change_events = load_project_data(db_client, project_id)

    return analyze_project_time_in_status(
        project_id, work_items, change_events, datetime.now(timezone.utc),
        working_days_only, reopened_only, completion_filter
    )


def run_individual_time_in_status_analysis(db_client: DatabaseClient, project_id: int,
                                           work_item_key: str, working_days_only: bool = False
                                           ) -> IndividualTimeInStatusResult:

    work_items, change_events = load_project_data(db_client, project_id, work_item_key)

    work_item = next((item for item in work_items if item.jira_issue_key == work_item_key), None)

    if work_item is None:
        raise ValueError(f"Work item {work_item_key} not found.")

    return analyze_individual_time_in_status(
        work_item, change_events, datetime.now(timezone.utc), working_days_only
    )


def run_process_conformance_analysis(db_client: DatabaseClient, project_id: int,
                                     workflow: ExpectedWorkflow) -> ProcessConformanceResult:

    work_items, change_events = load_project_data(db_client, project_id)

    return analyze_project_conformance(project_id, work_items, change_events, workflow)