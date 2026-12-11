import argparse
import json

from analytics.analysis_service import (
    run_project_analysis, run_time_in_status_analysis,
    run_individual_time_in_status_analysis, run_process_conformance_analysis
)
from analytics.cycle_time import MeasurementType
from analytics.serialization import serialize_analysis
from config.settings import Settings
from database.db_client import DatabaseClient
from models.expected_workflow import ExpectedWorkflow


def main() -> None:

    parser = argparse.ArgumentParser()

    parser.add_argument("--project-id", type=int, required=True)
    parser.add_argument("--measurement", choices=["cycle", "todo", "backlog", "rework"], default="cycle")
    parser.add_argument("--working-days-only", action="store_true")

    parser.add_argument("--analysis",
                        choices=["cycle-time", "time-in-status", "individual-time-in-status", "process-conformance"],
                        default="cycle-time")

    parser.add_argument("--work-item-key")
    parser.add_argument("--reopened-only", action="store_true")
    parser.add_argument("--expected-workflow", nargs="+")
    parser.add_argument("--completion-filter", choices=["completed", "all", "open"], default="completed")

    args = parser.parse_args()

    db_client = DatabaseClient(Settings())

    if args.analysis == "time-in-status":

        status_result = run_time_in_status_analysis(
            db_client, args.project_id, args.working_days_only, args.reopened_only, args.completion_filter
        )

        print(json.dumps(serialize_analysis(status_result)))
        return

    if args.analysis == "individual-time-in-status":

        if not args.work_item_key:
            parser.error("--work-item-key is required.")

        individual_result = run_individual_time_in_status_analysis(
            db_client, args.project_id, args.work_item_key, args.working_days_only
        )

        print(json.dumps(serialize_analysis(individual_result)))
        return

    if args.analysis == "process-conformance":

        if not args.expected_workflow:
            parser.error("--expected-workflow is required.")

        workflow = ExpectedWorkflow(args.expected_workflow)
        conformance_result = run_process_conformance_analysis(db_client, args.project_id, workflow)

        print(json.dumps(serialize_analysis(conformance_result)))
        return

    measurement: MeasurementType = args.measurement

    result = run_project_analysis(db_client, args.project_id, measurement, args.working_days_only)

    output = {
        "projectId": result.project_id,
        "measurement": result.measurement,
        "workingDaysOnly": result.working_days_only,
        "sampleCount": result.sample_count,
        "p50": result.p50,
        "p85": result.p85,
        "points": [
            {
                "key": point.key,
                "completedAt": point.completed_at.isoformat(),
                "duration": point.duration
            }
            for point in result.points
        ]
    }

    print(json.dumps(output))


if __name__ == "__main__":
    main()