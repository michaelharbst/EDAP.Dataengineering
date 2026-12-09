from config.settings import Settings
from extract.jira_client import JiraClient
from database.db_client import DatabaseClient
from database.data_source_loader import get_jira_data_source_id
from etl_pipeline import run_etl_pipeline


def _get_record_counts(db_client: DatabaseClient, base_url: str) -> dict[str, int]:
    connection = db_client.connect()

    try:
        source_id = get_jira_data_source_id(connection, base_url)
        assert source_id is not None

        cursor = connection.cursor()

        queries = {
            "projects": "SELECT COUNT(*) FROM Projects WHERE DataSourceId = ?",
            "work_items": "SELECT COUNT(*) FROM WorkItems WHERE DataSourceId = ?",
            "change_events": """
                SELECT COUNT(*) FROM ChangeEvents
                INNER JOIN WorkItems ON ChangeEvents.WorkItemId = WorkItems.Id
                WHERE WorkItems.DataSourceId = ?
            """
        }

        counts: dict[str, int] = {}

        for name, sql in queries.items():
            cursor.execute(sql, source_id)
            row = cursor.fetchone()
            assert row is not None
            counts[name] = int(row[0])

        return counts

    finally:
        connection.close()

def test_etl_pipeline_idempotency() -> None:
    settings = Settings()
    jira_client = JiraClient(settings)
    db_client = DatabaseClient(settings)

    jql = "project = SCRUM"

    # First committed import
    run_etl_pipeline(jira_client, db_client, jql)
    first_counts = _get_record_counts(db_client, jira_client.base_url)

    # Second committed import
    run_etl_pipeline(jira_client, db_client, jql)
    second_counts = _get_record_counts(db_client, jira_client.base_url)

    assert first_counts["projects"] > 0
    assert first_counts["work_items"] > 0
    assert first_counts["change_events"] > 0

    assert first_counts == second_counts