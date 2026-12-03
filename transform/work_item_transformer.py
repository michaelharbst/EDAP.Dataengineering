from typing import Any
from models.work_item_data import WorkItemData
from transform.validation import require_string, require_dict, optional_dict
from transform.validation import require_datetime, optional_datetime

def transform_work_item(data: dict[str, Any]) -> WorkItemData:
    fields = require_dict(data, "fields")
    project = require_dict(fields, "project")
    issue_type = require_dict(fields, "issuetype")
    status = require_dict(fields, "status")
    resolution = optional_dict(fields, "resolution")
    priority = optional_dict(fields, "priority")
    created_at = require_datetime(fields, "created")
    updated_at = require_datetime(fields, "updated")

    if updated_at < created_at:
        raise ValueError("Updated timestamp cannot be earlier than created timestamp.")

    return WorkItemData(
        jira_issue_id=require_string(data, "id"),
        jira_issue_key=require_string(data, "key"),
        jira_project_id=require_string(project, "id"),
        summary=require_string(fields, "summary"),
        issue_type=require_string(issue_type, "name"),
        status_id=require_string(status, "id"),
        status_name=require_string(status, "name"),
        resolution_id=require_string(resolution, "id") if resolution is not None else None,
        resolution_name=require_string(resolution, "name") if resolution is not None else None,
        priority=require_string(priority, "name") if priority is not None else None,
        created_at=created_at,
        updated_at=updated_at,
        resolved_at=optional_datetime(fields, "resolutiondate"),
        story_points=None
    )
