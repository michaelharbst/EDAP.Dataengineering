from dataclasses import dataclass
from datetime import datetime

@dataclass
class ChangeEventData:
    jira_issue_id: str
    jira_changelog_id: str
    change_index: int
    changed_at: datetime
    field_id: str | None
    field_name: str
    from_value_id: str | None
    from_value: str | None
    to_value_id: str | None
    to_value: str | None