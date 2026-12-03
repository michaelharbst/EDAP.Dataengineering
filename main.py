from config.settings import Settings
from extract.jira_client import JiraClient
from load.db_client import DatabaseClient
from load.work_item_loader import get_work_item_id
from load.change_event_loader import insert_change_event
from transform.change_event_transformer import transform_change_entry
from models.change_event_data import ChangeEventData

settings = Settings()
jira_client = JiraClient(settings)
db_client = DatabaseClient(settings)

jira_issue_id = "10000"
data_source_id = 1

raw_changelog = jira_client.get_changelog(jira_issue_id)
change_events: list[ChangeEventData] = []

for entry in raw_changelog:
    change_events.extend(transform_change_entry(jira_issue_id, entry))

connection = db_client.connect()

try:
    work_item_id = get_work_item_id(connection, data_source_id, jira_issue_id)

    for event in change_events:
        event_id = insert_change_event(connection, work_item_id, event)
        print(f"Inserted ChangeEvent {event_id}: {event.field_name}")

    connection.commit()
    print(f"Transaction committed: {len(change_events)} change events")

except Exception:
    connection.rollback()
    raise

finally:
    connection.close()