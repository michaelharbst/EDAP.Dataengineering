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