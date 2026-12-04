import pyodbc
from models.change_event_data import ChangeEventData

def insert_change_event(connection: pyodbc.Connection, work_item_id: int,
                        event: ChangeEventData) -> int:
    cursor = connection.cursor()

    sql = """
        INSERT INTO ChangeEvents (
            WorkItemId, JiraChangelogId, ChangeIndex, ChangedAt,
            FieldId, FieldName, FromValueId, FromValue, ToValueId, ToValue
        )
        OUTPUT INSERTED.Id
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """

    cursor.execute(
        sql, work_item_id, event.jira_changelog_id, event.change_index,
        event.changed_at, event.field_id, event.field_name,
        event.from_value_id, event.from_value, event.to_value_id, event.to_value
    )

    row = cursor.fetchone()

    if row is None:
        raise RuntimeError("ChangeEvent insertion did not return an ID.")

    return int(row[0])

def get_change_event_id(connection: pyodbc.Connection, work_item_id: int,
                        jira_changelog_id: str, change_index: int) -> int | None:
    cursor = connection.cursor()

    sql = """
        SELECT Id FROM ChangeEvents
        WHERE WorkItemId = ? AND JiraChangelogId = ? AND ChangeIndex = ?
    """

    cursor.execute(sql, work_item_id, jira_changelog_id, change_index)
    row = cursor.fetchone()

    if row is None:
        return None

    return int(row[0])

def get_or_create_change_event(connection: pyodbc.Connection, work_item_id: int,
                               event: ChangeEventData) -> int:
    event_id = get_change_event_id(connection, work_item_id, event.jira_changelog_id, event.change_index)

    if event_id is not None:
        return event_id

    return insert_change_event(connection, work_item_id, event)