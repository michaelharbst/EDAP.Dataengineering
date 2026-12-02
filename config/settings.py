import os
from dotenv import load_dotenv

class Settings:
    def __init__(self) -> None:
        load_dotenv()

        self.jira_base_url: str = self.get_required("JIRA_BASE_URL")
        self.jira_email: str = self.get_required("JIRA_EMAIL")
        self.jira_api_token: str = self.get_required("JIRA_API_TOKEN")

        self.db_server: str = self.get_required("DB_SERVER")
        self.db_name: str = self.get_required("DB_NAME")
        self.db_driver: str = self.get_required("DB_DRIVER")

    @staticmethod
    def get_required(name: str) -> str:
        value = os.getenv(name)
        if value is None:
            raise ValueError(f"Environment variable '{name}' is required but not set.")
        return value