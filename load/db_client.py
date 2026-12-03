import pyodbc
from config.settings import Settings

class DatabaseClient:
    def __init__(self, settings: Settings) -> None:
        self.connection_string = (
            f"DRIVER={{{settings.db_driver}}};"
            f"SERVER={settings.db_server};"
            f"DATABASE={settings.db_name};"
            "Trusted_Connection=yes;"
            "TrustServerCertificate=yes;"
        )

    def connect(self) -> pyodbc.Connection:
        return pyodbc.connect(self.connection_string, timeout=60)