from datetime import datetime, timedelta


SECONDS_PER_DAY = 86400


def calculate_duration(
        start: datetime,
        end: datetime,
        working_days_only: bool = False
) -> float:

    if end < start:
        raise ValueError("End time cannot be before start time.")

    if not working_days_only:
        return (end - start).total_seconds() / SECONDS_PER_DAY

    total_seconds = 0.0
    current = start

    while current < end:
        next_midnight = (
            current.replace(hour=0, minute=0, second=0, microsecond=0)
            + timedelta(days=1)
        )

        interval_end = min(next_midnight, end)

        if current.weekday() < 5:
            total_seconds += (interval_end - current).total_seconds()

        current = interval_end

    return total_seconds / SECONDS_PER_DAY