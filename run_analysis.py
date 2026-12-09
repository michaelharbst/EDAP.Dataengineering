import argparse
import json

from analytics.analysis_service import run_project_analysis
from analytics.cycle_time import MeasurementType
from config.settings import Settings
from database.db_client import DatabaseClient


def main() -> None:

    parser = argparse.ArgumentParser()

    parser.add_argument("--project-id", type=int, required=True)

    parser.add_argument(
        "--measurement",
        choices=["cycle", "todo", "backlog", "rework"],
        default="cycle"
    )

    parser.add_argument("--working-days-only", action="store_true")

    args = parser.parse_args()

    measurement: MeasurementType = args.measurement

    db_client = DatabaseClient(Settings())

    result = run_project_analysis(
        db_client,
        args.project_id,
        measurement,
        args.working_days_only
    )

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