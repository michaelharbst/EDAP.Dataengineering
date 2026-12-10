from models.status_interval import StatusInterval
from typing import Literal
from models.expected_workflow import ExpectedWorkflow



def is_reopened(
        intervals: list[StatusInterval],
        final_status: str = "Done"
) -> bool:

    return any(
        interval.status_name == final_status
        for interval in intervals[:-1]
    )

ConformanceResult = Literal["compliant", "incomplete", "deviation"]


def evaluate_conformance(
        intervals: list[StatusInterval],
        workflow: ExpectedWorkflow
) -> ConformanceResult:

    observed = [interval.status_name for interval in intervals]
    expected = workflow.statuses

    if not observed:
        raise ValueError("Status history is empty.")

    if observed == expected:
        return "compliant"

    if observed == expected[:len(observed)]:
        return "incomplete"

    return "deviation"