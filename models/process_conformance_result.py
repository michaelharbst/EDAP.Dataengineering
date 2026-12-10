from dataclasses import dataclass

from analytics.process_conformance import ConformanceResult


@dataclass
class WorkItemConformanceResult:
    key: str
    observed_statuses: list[str]
    result: ConformanceResult
    reopened: bool


@dataclass
class ProcessConformanceResult:
    project_id: int
    expected_statuses: list[str]
    workitem_count: int
    excluded_count: int
    compliant_count: int
    incomplete_count: int
    deviation_count: int
    reopened_count: int
    work_items: list[WorkItemConformanceResult]