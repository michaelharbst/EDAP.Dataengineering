from typing import Any

import requests
from config.settings import Settings


class JiraClient:

    def __init__(self, settings: Settings) -> None:
        self.base_url: str = settings.jira_base_url.rstrip("/")

        self.session = requests.Session()

        self.session.auth = (
            settings.jira_email,
            settings.jira_api_token
        )

        self.session.headers.update({
            "Accept": "application/json"
        })

        self.timeout: int = 30

    def get(self, endpoint: str) -> Any:
        url = f"{self.base_url}{endpoint}"

        response = self.session.get(
            url,
            timeout=self.timeout
        )

        response.raise_for_status()

        return response.json()

    def get_current_user(self) -> dict[str, Any]:
        return self.get("/rest/api/3/myself")

    def get_projects(self) -> dict[str, Any]:
        return self.get("/rest/api/3/project/search")