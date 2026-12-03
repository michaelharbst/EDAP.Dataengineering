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