from typing import Any
from models.change_event_data import ChangeEventData
from transform.validation import require_string, optional_string
from transform.validation import require_datetime, require_dict_list, optional_raw_string

def transform_change_entry(jira_issue_id: str, data: dict[str, Any]) -> list[ChangeEventData]:
    changelog_id = require_string(data, "id")
    changed_at = require_datetime(data, "created")
    items = require_dict_list(data, "items")

    results: list[ChangeEventData] = []

    for index, item in enumerate(items):
        results.append(ChangeEventData(
            jira_issue_id=jira_issue_id,
            jira_changelog_id=changelog_id,
            change_index=index,
            changed_at=changed_at,
            field_id=optional_string(item, "fieldId"),
            field_name=require_string(item, "field"),
            from_value_id=optional_raw_string(item, "from"),
            from_value=optional_raw_string(item, "fromString"),
            to_value_id=optional_raw_string(item, "to"),
            to_value=optional_raw_string(item, "toString")
        ))

    return results