from datetime import datetime
from typing import Literal

from analytics.duration import calculate_duration
from models.change_event_data import ChangeEventData


MeasurementType = Literal["cycle", "todo", "backlog", "rework"]


def determine_start_time(
        events: list[ChangeEventData],
        created_at: datetime | None,
        measurement: MeasurementType
) -> datetime | None:

    if measurement == "backlog":
        return created_at

    if measurement == "cycle":
        start_times = [
            event.changed_at for event in events
            if event.to_value == "In Progress"
        ]

    elif measurement == "todo":
        if events and events[0].from_value == "To Do":
            return created_at

        start_times = [
            event.changed_at for event in events
            if event.to_value == "To Do"
        ]

    elif measurement == "rework":
        start_times = [
            event.changed_at for event in events
            if event.from_value == "Done"
            and event.to_value != "Done"
        ]

    else:
        raise ValueError(f"Unknown measurement type: {measurement}")

    return min(start_times) if start_times else None


def calculate_cycle_time(
        events: list[ChangeEventData],
        current_status: str,
        created_at: datetime | None = None,
        measurement: MeasurementType = "cycle",
        working_days_only: bool = False
) -> float | None:

    if current_status != "Done":
        return None

    status_events = sorted(
        [event for event in events if event.field_name == "status"],
        key=lambda event: event.changed_at
    )

    end_times = [
        event.changed_at for event in status_events
        if event.to_value == "Done"
    ]

    if not end_times:
        return None

    start = determine_start_time(status_events, created_at, measurement)
    end = max(end_times)

    if start is None or end < start:
        return None

    return calculate_duration(start, end, working_days_only)