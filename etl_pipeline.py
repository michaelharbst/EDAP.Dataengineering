from extract.jira_client import JiraClient
from database.change_event_loader import get_or_create_change_event
from database.data_source_loader import get_or_create_jira_data_source, get_or_create_synthetic_data_source
from database.db_client import DatabaseClient
from database.project_loader import upsert_project, read_work_items
from database.work_item_loader import upsert_work_item
from models.change_event_data import ChangeEventData
from models.project_data import ProjectData
from models.work_item_data import WorkItemData
from transform.change_event_transformer import transform_change_entry
from transform.work_item_transformer import transform_work_item
from transform.project_transformer import transform_project


def _extract_projects(jira_client: JiraClient) -> list[ProjectData]:
    raw_projects = jira_client.get_projects()
    return [transform_project(project) for project in raw_projects]


def _extract_work_items(jira_client: JiraClient, jql: str) -> list[WorkItemData]:
    raw_work_items = jira_client.search_work_items(jql)
    return [transform_work_item(work_item) for work_item in raw_work_items]


def _extract_change_events(jira_client: JiraClient, work_items: list[WorkItemData]) -> list[ChangeEventData]:
    change_events: list[ChangeEventData] = []

    for work_item in work_items:
        raw_changelog = jira_client.get_changelog(work_item.jira_issue_id)

        for entry in raw_changelog:
            change_events.extend(transform_change_entry(work_item.jira_issue_id, entry))

    return change_events


def _calculate_import_statistics(existing_items: list[WorkItemData],
                                 incoming_items: list[WorkItemData]) -> dict[str, int]:

    existing = {item.jira_issue_id: item for item in existing_items}
    incoming = {item.jira_issue_id: item for item in incoming_items}

    new_ids = incoming.keys() - existing.keys()
    missing_ids = existing.keys() - incoming.keys()
    common_ids = existing.keys() & incoming.keys()

    updated_count = sum(
        1 for issue_id in common_ids
        if incoming[issue_id].updated_at != existing[issue_id].updated_at
    )

    return {
        "newCount": len(new_ids),
        "updatedCount": updated_count,
        "unchangedCount": len(common_ids) - updated_count,
        "missingCount": len(missing_ids)
    }


def _load_data(db_client: DatabaseClient, base_url: str | None,
               projects: list[ProjectData], work_items: list[WorkItemData],
               change_events: list[ChangeEventData],
               is_synthetic: bool = False, source_name: str = "Jira Cloud",
               target_project_key: str | None = None) -> dict[str, int]:

    connection = db_client.connect()

    try:
        if is_synthetic:
            data_source_id = get_or_create_synthetic_data_source(connection, source_name)
        else:
            if base_url is None:
                raise ValueError("Jira data source requires a base URL.")

            data_source_id = get_or_create_jira_data_source(connection, source_name, base_url)

        project_ids: dict[str, int] = {}
        work_item_ids: dict[str, int] = {}

        for project in projects:
            project_id = upsert_project(connection, data_source_id, project)
            project_ids[project.jira_project_id] = project_id

        statistics: dict[str, int] = {}
        target_project_id: int | None = None

        if target_project_key is not None:
            target_project = next(p for p in projects if p.jira_project_key == target_project_key)
            target_project_id = project_ids[target_project.jira_project_id]

            existing_items = read_work_items(connection, target_project_id)

            statistics = _calculate_import_statistics(existing_items, work_items)

        for work_item in work_items:
            project_id = project_ids[work_item.jira_project_id]
            work_item_id = upsert_work_item(connection, data_source_id, project_id, work_item)
            work_item_ids[work_item.jira_issue_id] = work_item_id

        for event in change_events:
            work_item_id = work_item_ids[event.jira_issue_id]
            get_or_create_change_event(connection, work_item_id, event)

        if target_project_id is not None:
            cursor = connection.cursor()

            cursor.execute(
                "SELECT COUNT(*) FROM WorkItems WHERE ProjectId = ?",
                target_project_id
            )

            row = cursor.fetchone()

            if row is None:
                raise RuntimeError("Failed to count imported work items.")

            statistics["totalCount"] = int(row[0])

        connection.commit()

        return statistics

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def run_etl_pipeline(jira_client: JiraClient, db_client: DatabaseClient,
                     jql: str, project_key: str | None = None) -> dict[str, int]:

    projects = _extract_projects(jira_client)

    if not projects:
        raise ValueError("No accessible Jira projects found. Check credentials and permissions.")

    if project_key is not None:
        projects = [p for p in projects if p.jira_project_key == project_key]

        if not projects:
            raise ValueError(f"Jira project {project_key} not found or inaccessible.")

    print(f"Extracted {len(projects)} projects")

    work_items = _extract_work_items(jira_client, jql)
    print(f"Extracted {len(work_items)} work items")

    change_events = _extract_change_events(jira_client, work_items)
    print(f"Extracted {len(change_events)} change events")

    statistics = _load_data(
        db_client, jira_client.base_url, projects, work_items,
        change_events, target_project_key=project_key
    )

    print("ETL pipeline completed successfully.")

    return statistics