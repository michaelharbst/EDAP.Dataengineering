import pytest
import pyodbc
from typing import Iterator
from datetime import datetime, timezone
from uuid import uuid4

from config.settings import Settings
from etl_pipeline import _load_data
from database.db_client import DatabaseClient
from database.data_source_loader import get_jira_data_source_id, get_or_create_jira_data_source
from database.project_loader import upsert_project
from database.work_item_loader import upsert_work_item
from database.change_event_loader import get_or_create_change_event
from models.project_data import ProjectData
from models.work_item_data import WorkItemData
from models.change_event_data import ChangeEventData


@pytest.fixture
def connection() -> Iterator[pyodbc.Connection]:
    db_client = DatabaseClient(Settings())
    connection = db_client.connect()

    try:
        yield connection
    finally:
        try:
            connection.rollback()
        finally:
            connection.close()

def test_sql_loading_idempotency(connection: pyodbc.Connection) -> None:
    base_url = f"https://{uuid4()}.example.invalid"
    timestamp = datetime(2026, 12, 3, 12, 0, tzinfo=timezone.utc)

    project = ProjectData("10000", "TEST", "Test Project")

    work_item = WorkItemData(
        jira_issue_id="10000", jira_issue_key="TEST-1",
        jira_project_id="10000", summary="Test WorkItem",
        issue_type="Story", status_id="10001", status_name="In Progress",
        resolution_id=None, resolution_name=None, priority="Medium",
        created_at=timestamp, updated_at=timestamp,
        resolved_at=None, story_points=None
    )

    event = ChangeEventData(
        jira_issue_id="10000", jira_changelog_id="10001",
        change_index=0, changed_at=timestamp,
        field_id="status", field_name="status",
        from_value_id="10000", from_value="To Do",
        to_value_id="10001", to_value="In Progress"
    )

    # First import
    source_id = get_or_create_jira_data_source(connection, "Integration Test", base_url)
    project_id = upsert_project(connection, source_id, project)
    work_item_id = upsert_work_item(connection, source_id, project_id, work_item)
    event_id = get_or_create_change_event(connection, work_item_id, event)

    # Repeated import
    assert get_or_create_jira_data_source(connection, "Integration Test", base_url) == source_id
    assert upsert_project(connection, source_id, project) == project_id
    assert upsert_work_item(connection, source_id, project_id, work_item) == work_item_id
    assert get_or_create_change_event(connection, work_item_id, event) == event_id

    # Update existing data
    project.name = "Updated Project"
    work_item.summary = "Updated WorkItem"
    work_item.priority = "High"

    assert upsert_project(connection, source_id, project) == project_id
    assert upsert_work_item(connection, source_id, project_id, work_item) == work_item_id

    # Verify persisted values
    cursor = connection.cursor()

    cursor.execute("SELECT Name FROM Projects WHERE Id = ?", project_id)
    row = cursor.fetchone()
    assert row is not None
    assert row[0] == "Updated Project"

    cursor.execute("SELECT Summary, Priority FROM WorkItems WHERE Id = ?", work_item_id)
    row = cursor.fetchone()
    assert row is not None
    assert tuple(row) == ("Updated WorkItem", "High")

    # Verify no duplicates
    cursor.execute("SELECT COUNT(*) FROM DataSources WHERE BaseUrl = ?", base_url)
    row = cursor.fetchone()
    assert row is not None
    assert row[0] == 1

    cursor.execute("SELECT COUNT(*) FROM Projects WHERE DataSourceId = ?", source_id)
    row = cursor.fetchone()
    assert row is not None
    assert row[0] == 1

    cursor.execute("SELECT COUNT(*) FROM WorkItems WHERE DataSourceId = ?", source_id)
    row = cursor.fetchone()
    assert row is not None
    assert row[0] == 1

    cursor.execute("SELECT COUNT(*) FROM ChangeEvents WHERE WorkItemId = ?", work_item_id)
    row = cursor.fetchone()
    assert row is not None
    assert row[0] == 1

def test_sql_loading_rollback() -> None:
    db_client = DatabaseClient(Settings())
    base_url = f"https://{uuid4()}.example.invalid"
    timestamp = datetime(2026, 12, 3, 12, 0, tzinfo=timezone.utc)

    projects = [ProjectData("10000", "TEST", "Test Project")]

    work_items = [
        WorkItemData(
            jira_issue_id="10000", jira_issue_key="TEST-1",
            jira_project_id="NON_EXISTING_PROJECT",
            summary="Test WorkItem",
            issue_type="Story", status_id="10001", status_name="To Do",
            resolution_id=None, resolution_name=None, priority="Medium",
            created_at=timestamp, updated_at=timestamp,
            resolved_at=None, story_points=None
        )
    ]

    with pytest.raises(KeyError, match="NON_EXISTING_PROJECT"):
        _load_data(db_client, base_url, projects, work_items, [])

    connection = db_client.connect()

    try:
        assert get_jira_data_source_id(connection, base_url) is None
    finally:
        connection.close()