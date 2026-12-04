import pytest
from typing import Any
from models.project_data import ProjectData
from transform.project_transformer import transform_project


def test_transform_project_valid() -> None:
    data = {"id": "10000", "key": "SCRUM", "name": "My Scrum Space"}

    expected = ProjectData("10000", "SCRUM", "My Scrum Space")

    assert transform_project(data) == expected


@pytest.mark.parametrize("field", ["id", "key", "name"])
def test_transform_project_missing_field(field: str) -> None:
    data = {"id": "10000", "key": "SCRUM", "name": "My Scrum Space"}
    del data[field]

    with pytest.raises(ValueError):
        transform_project(data)


@pytest.mark.parametrize("field", ["id", "key", "name"])
@pytest.mark.parametrize("value", [None, "", 123])
def test_transform_project_invalid_field(field: str, value: Any) -> None:
    data: dict[str, Any] = {"id": "10000", "key": "SCRUM", "name": "My Scrum Space"}
    data[field] = value

    with pytest.raises(ValueError):
        transform_project(data)