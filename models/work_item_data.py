from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal

@dataclass
class WorkItemData:
    jira_issue_id: str
    jira_issue_key: str
    jira_project_id: str
    summary: str
    issue_type: str
    status_id: str
    status_name: str
    resolution_id: str | None
    resolution_name: str | None
    priority: str | None
    created_at: datetime
    updated_at: datetime
    resolved_at: datetime | None
    story_points: Decimal | None