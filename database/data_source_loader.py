from datetime import datetime, timezone
import pyodbc

def insert_data_source(connection: pyodbc.Connection, name: str, base_url: str | None,
                       is_synthetic: bool) -> int:
    cursor = connection.cursor()

    sql = """
        INSERT INTO DataSources (Name, BaseUrl, IsSynthetic, CreatedAt)
        OUTPUT INSERTED.Id
        VALUES (?, ?, ?, ?)
    """

    cursor.execute(sql, name, base_url, is_synthetic, datetime.now(timezone.utc))

    row = cursor.fetchone()

    if row is None:
        raise RuntimeError("DataSource insertion did not return an ID.")

    return int(row[0])

def get_jira_data_source_id(connection: pyodbc.Connection, base_url: str) -> int | None:
    cursor = connection.cursor()

    sql = """ SELECT Id FROM DataSources WHERE BaseUrl = ? AND IsSynthetic = 0 """

    cursor.execute(sql, base_url.rstrip('/'))

    row = cursor.fetchone()

    if row is None:
        return None

    return int(row[0])

def get_or_create_jira_data_source(connection: pyodbc.Connection, name: str, base_url: str) -> int:
    base_url = base_url.rstrip('/')
    data_source_id = get_jira_data_source_id(connection, base_url)

    if data_source_id is not None:
        return data_source_id

    return insert_data_source(connection, name, base_url, False)

def get_or_create_synthetic_data_source(
        connection: pyodbc.Connection, name: str) -> int:

    cursor = connection.cursor()
    cursor.execute(
        "SELECT Id FROM DataSources WHERE Name = ? AND IsSynthetic = 1",
        name
    )

    row = cursor.fetchone()

    if row is not None:
        return int(row[0])

    return insert_data_source(connection, name, None, True)

