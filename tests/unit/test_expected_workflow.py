import pytest

from models.expected_workflow import ExpectedWorkflow


def test_valid_workflow():
    workflow = ExpectedWorkflow([
        "To Do", "In Progress", "In Review", "Done"
    ])

    assert workflow.final_status == "Done"


@pytest.mark.parametrize("statuses", [
    [],
    ["Done"],
    ["To Do", "", "Done"],
    ["To Do", "In Progress", "In Progress", "Done"]
])
def test_invalid_workflow(statuses: list[str]):
    with pytest.raises(ValueError):
        ExpectedWorkflow(statuses)