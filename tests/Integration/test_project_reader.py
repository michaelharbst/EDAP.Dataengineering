from config.settings import Settings
from database.db_client import DatabaseClient
from database.project_loader import read_work_items, read_change_events


def test_read_synthetic_project():
    db_client = DatabaseClient(Settings())
    connection = db_client.connect()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT p.Id
            FROM Projects p
            JOIN DataSources ds ON ds.Id = p.DataSourceId
            WHERE p.JiraProjectKey = 'HEALTHY'
              AND ds.Name = 'Synthetic Demo'
              AND ds.IsSynthetic = 1
        """)

        row = cursor.fetchone()
        assert row is not None

        project_id = int(row[0])

        work_items = read_work_items(connection, project_id)
        events = read_change_events(connection, project_id)

        assert len(work_items) == 1000
        assert len(events) == 2881

        work_item_ids = {item.jira_issue_id for item in work_items}

        assert all(
            event.jira_issue_id in work_item_ids
            for event in events
        )

    finally:
        connection.close()