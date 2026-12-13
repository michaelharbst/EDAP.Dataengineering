from datetime import timezone

import pyodbc

from models.project_data import ProjectData
from models.work_item_data import WorkItemData
from models.change_event_data import ChangeEventData


def insert_project(connection: pyodbc.Connection, data_source_id: int, project: ProjectData) -> int:
    cursor = connection.cursor()

    sql = """
        INSERT INTO Projects (DataSourceId, JiraProjectId, JiraProjectKey, Name)
        OUTPUT INSERTED.Id
        VALUES (?, ?, ?, ?)
    """

    cursor.execute(sql, data_source_id, project.jira_project_id, project.jira_project_key, project.name)

    row = cursor.fetchone()

    if row is None:
        raise RuntimeError("Project insertion did not return an ID.")

    return int(row[0])


def get_project_id(connection: pyodbc.Connection, data_source_id: int, jira_project_id: str) -> int | None:
    cursor = connection.cursor()

    sql = """
        SELECT Id FROM Projects
        WHERE DataSourceId = ? AND JiraProjectId = ?
    """

    cursor.execute(sql, data_source_id, jira_project_id)
    row = cursor.fetchone()

    if row is None:
        return None

    return int(row[0])


def update_project(connection: pyodbc.Connection, project_id: int, project: ProjectData) -> None:
    cursor = connection.cursor()

    sql = """
        UPDATE Projects
        SET JiraProjectKey = ?, Name = ?
        WHERE Id = ?
    """

    cursor.execute(sql, project.jira_project_key, project.name, project_id)


def upsert_project(connection: pyodbc.Connection, data_source_id: int, project: ProjectData) -> int:
    project_id = get_project_id(connection, data_source_id, project.jira_project_id)

    if project_id is None:
        return insert_project(connection, data_source_id, project)
    else:
        update_project(connection, project_id, project)
        return project_id


def read_work_items(connection: pyodbc.Connection, project_id: int, work_item_key: str | None = None) -> list[WorkItemData]:
    cursor = connection.cursor()

    sql = """
        SELECT
            w.JiraIssueId,
            w.JiraIssueKey,
            p.JiraProjectId,
            w.Summary,
            w.IssueType,
            w.StatusId,
            w.StatusName,
            w.ResolutionId,
            w.ResolutionName,
            w.Priority,
            w.CreatedAt,
            w.UpdatedAt,
            w.ResolvedAt,
            w.StoryPoints
        FROM WorkItems w
        JOIN Projects p ON p.Id = w.ProjectId
        WHERE w.ProjectId = ?
    """

    if work_item_key is not None:
        sql += " AND w.JiraIssueKey = ?"
        cursor.execute(sql, project_id, work_item_key)
    else:
        cursor.execute(sql, project_id)

    return [
        WorkItemData(
            jira_issue_id=row.JiraIssueId,
            jira_issue_key=row.JiraIssueKey,
            jira_project_id=row.JiraProjectId,
            summary=row.Summary,
            issue_type=row.IssueType,
            status_id=row.StatusId,
            status_name=row.StatusName,
            resolution_id=row.ResolutionId,
            resolution_name=row.ResolutionName,
            priority=row.Priority,
            created_at=row.CreatedAt.replace(tzinfo=timezone.utc),
            updated_at=row.UpdatedAt.replace(tzinfo=timezone.utc),
            resolved_at=(
                row.ResolvedAt.replace(tzinfo=timezone.utc)
                if row.ResolvedAt is not None else None
            ),
            story_points=row.StoryPoints
        )
        for row in cursor.fetchall()
    ]


def read_change_events(connection: pyodbc.Connection, project_id: int, work_item_key: str | None = None) -> list[ChangeEventData]:
    cursor = connection.cursor()

    sql = """
        SELECT
            w.JiraIssueId,
            c.JiraChangelogId,
            c.ChangeIndex,
            c.ChangedAt,
            c.FieldId,
            c.FieldName,
            c.FromValueId,
            c.FromValue,
            c.ToValueId,
            c.ToValue
        FROM ChangeEvents c
        JOIN WorkItems w ON w.Id = c.WorkItemId
        WHERE w.ProjectId = ?
    """

    if work_item_key is not None:
        sql += " AND w.JiraIssueKey = ?"

    sql += " ORDER BY c.ChangedAt, c.Id"

    if work_item_key is not None:
        cursor.execute(sql, project_id, work_item_key)
    else:
        cursor.execute(sql, project_id)

    return [
        ChangeEventData(
            jira_issue_id=row.JiraIssueId,
            jira_changelog_id=row.JiraChangelogId,
            change_index=row.ChangeIndex,
            changed_at=row.ChangedAt.replace(tzinfo=timezone.utc),
            field_id=row.FieldId,
            field_name=row.FieldName,
            from_value_id=row.FromValueId,
            from_value=row.FromValue,
            to_value_id=row.ToValueId,
            to_value=row.ToValue
        )
        for row in cursor.fetchall()
    ]