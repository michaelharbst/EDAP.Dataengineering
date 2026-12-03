import pyodbc
from models.work_item_data import WorkItemData

def insert_work_item(connection: pyodbc.Connection, data_source_id: int,
                     project_id: int, work_item: WorkItemData) -> int:
    cursor = connection.cursor()

    sql = """
        INSERT INTO WorkItems (
            DataSourceId, ProjectId, JiraIssueId, JiraIssueKey,
            Summary, IssueType, StatusId, StatusName,
            ResolutionId, ResolutionName, Priority,
            CreatedAt, UpdatedAt, ResolvedAt, StoryPoints
        )
        OUTPUT INSERTED.Id
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """

    cursor.execute(
        sql, data_source_id, project_id, work_item.jira_issue_id,
        work_item.jira_issue_key, work_item.summary, work_item.issue_type,
        work_item.status_id, work_item.status_name, work_item.resolution_id,
        work_item.resolution_name, work_item.priority,
        work_item.created_at, work_item.updated_at,
        work_item.resolved_at, work_item.story_points
    )

    row = cursor.fetchone()

    if row is None:
        raise RuntimeError("WorkItem insertion did not return an ID.")

    return int(row[0])

def get_work_item_id(connection: pyodbc.Connection, data_source_id: int, jira_issue_id: str) -> int:
    cursor = connection.cursor()

    sql = """
        SELECT Id FROM WorkItems
        WHERE DataSourceId = ? AND JiraIssueId = ?
    """

    cursor.execute(sql, data_source_id, jira_issue_id)
    row = cursor.fetchone()

    if row is None:
        raise ValueError(f"WorkItem '{jira_issue_id}' not found in DataSource {data_source_id}.")

    return int(row[0])