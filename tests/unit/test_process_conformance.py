from datetime import datetime, timezone
import pytest
from analytics.process_conformance import is_reopened
from models.status_interval import StatusInterval
from models.expected_workflow import ExpectedWorkflow
from analytics.process_conformance import evaluate_conformance

@pytest.mark.parametrize("statuses, expected", [
    (["To Do", "In Progress", "Done"], False),
    (["To Do", "In Progress"], False),
    (["To Do", "In Progress", "Done", "In Progress"], True),
    (["To Do", "In Progress", "Done", "In Progress", "Done"], True),
    (["To Do", "In Progress", "In Review", "In Progress"], False)
])
def test_is_reopened(statuses: list[str], expected: bool):
    start = datetime(2026, 1, 1, tzinfo=timezone.utc)

    intervals = [
        StatusInterval(status, start, None)
        for status in statuses
    ]

    assert is_reopened(intervals) == expected

@pytest.mark.parametrize("statuses, expected", [
    (["To Do", "In Progress", "In Review", "Done"], "compliant"),
    (["To Do", "In Progress"], "incomplete"),
    (["To Do", "In Progress", "Done"], "deviation"),
    (["In Progress", "Done"], "deviation"),
    (["To Do", "In Progress", "In Review", "In Progress"], "deviation"),
    (["To Do", "In Progress", "In Review", "Done", "In Progress"], "deviation")
])
def test_evaluate_conformance(statuses: list[str], expected: str):
    start = datetime(2026, 1, 1, tzinfo=timezone.utc)

    workflow = ExpectedWorkflow([
        "To Do", "In Progress", "In Review", "Done"
    ])

    intervals = [
        StatusInterval(status, start, None)
        for status in statuses
    ]

    assert evaluate_conformance(intervals, workflow) == expected