from dataclasses import dataclass
from datetime import datetime


@dataclass
class CycleTimePoint:
    key: str
    completed_at: datetime
    duration: float


@dataclass
class CycleTimeResult:
    project_id: int
    measurement: str
    working_days_only: bool
    sample_count: int
    p50: float | None
    p85: float | None
    points: list[CycleTimePoint]