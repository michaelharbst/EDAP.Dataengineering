from typing import Any
from models.project_data import ProjectData
from transform.validation import require_string

def transform_project(data: dict[str, Any]) -> ProjectData:
    return ProjectData(
        jira_project_id=require_string(data, "id"),
        jira_project_key=require_string(data, "key"),
        name=require_string(data, "name")
    )