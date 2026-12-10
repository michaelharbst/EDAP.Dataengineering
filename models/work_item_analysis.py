from dataclasses import dataclass

from models.status_interval import StatusInterval


@dataclass
class WorkItemAnalysis:
    key: str
    current_status: str
    intervals: list[StatusInterval]
    reopened: bool