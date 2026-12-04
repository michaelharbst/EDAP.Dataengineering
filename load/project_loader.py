import pyodbc
from models.project_data import ProjectData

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