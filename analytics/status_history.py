from datetime import datetime

from models.change_event_data import ChangeEventData
from models.status_interval import StatusInterval


def reconstruct_status_intervals(
        created_at: datetime,
        current_status: str,
        events: list[ChangeEventData]
) -> list[StatusInterval]:

    status_events = sorted(
        [event for event in events if event.field_name == "status"],
        key=lambda event: event.changed_at
    )

    if not status_events:
        return [StatusInterval(current_status, created_at, None)]

    intervals: list[StatusInterval] = []

    status = status_events[0].from_value

    if status is None:
        raise ValueError("Initial status is missing.")

    started_at = created_at

    for event in status_events:

        if event.changed_at < started_at:
            raise ValueError("Invalid status event timestamp.")

        if event.from_value != status:
            raise ValueError("Inconsistent status history.")

        if event.to_value is None:
            raise ValueError("Target status is missing.")

        intervals.append(StatusInterval(
            status_name=status,
            started_at=started_at,
            ended_at=event.changed_at
        ))

        status = event.to_value
        started_at = event.changed_at

    if status != current_status:
        raise ValueError("Status history does not match current status.")

    intervals.append(StatusInterval(
        status_name=status,
        started_at=started_at,
        ended_at=None
    ))

    return intervals