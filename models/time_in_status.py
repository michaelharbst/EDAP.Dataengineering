from dataclasses import dataclass

from models.status_statistics import StatusStatistics
from models.status_interval import StatusInterval


@dataclass
class IndividualTimeInStatusResult:
    key: str
    summary: str
    reopened: bool
    intervals: list[StatusInterval]
    totals: dict[str, float]


@dataclass
class TimeInStatusResult:
    project_id: int
    working_days_only: bool
    workitem_count: int
    excluded_count: int
    statistics: dict[str, StatusStatistics]
    total_duration: StatusStatistics