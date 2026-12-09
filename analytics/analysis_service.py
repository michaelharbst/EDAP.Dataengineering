from analytics.cycle_time import MeasurementType
from analytics.project_analysis import analyze_project
from database.db_client import DatabaseClient
from database.project_loader import read_work_items, read_change_events
from models.cycle_time_result import CycleTimeResult


def run_project_analysis(
        db_client: DatabaseClient,
        project_id: int,
        measurement: MeasurementType = "cycle",
        working_days_only: bool = False
) -> CycleTimeResult:

    connection = db_client.connect()

    try:
        work_items = read_work_items(connection, project_id)
        change_events = read_change_events(connection, project_id)

    finally:
        connection.close()

    return analyze_project(
        project_id,
        work_items,
        change_events,
        measurement,
        working_days_only
    )