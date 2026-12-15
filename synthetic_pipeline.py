from database.db_client import DatabaseClient
from synthetic.generator import generate_project
from etl_pipeline import _load_data


def run_synthetic_pipeline(db_client: DatabaseClient) -> None:

    scenarios = [
        ("HEALTHY", "Healthy Team", 1000, 1.0, 0.05, 0.02, 42),
        ("BOTTLENECK", "Bottleneck Team", 1000, 12.0, 0.25, 0.05, 43),
        ("UNSTABLE", "Unstable Team", 1000, 3.0, 0.10, 0.25, 44),
        ("HEALTH", "Healthy Team - Demo", 100, 1.0, 0.05, 0.02, 42),
        ("BOTTLE", "Bottleneck Team - Demo", 100, 12.0, 0.25, 0.05, 43),
        ("UNSTAB", "Unstable Team - Demo", 100, 3.0, 0.10, 0.25, 44)
    ]

    for scenario in scenarios:
        project, work_items, events = generate_project(*scenario)

        _load_data(
            db_client, None, [project], work_items, events,
            is_synthetic=True, source_name="Synthetic Demo"
        )

        print(f"{project.name}: {len(work_items)} work items, {len(events)} change events")

    print("Synthetic data generation completed successfully.")