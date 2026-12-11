from dataclasses import dataclass


@dataclass
class StatusStatistics:
    status_name: str
    workitem_count: int
    mean: float | None
    p50: float | None
    p85: float | None