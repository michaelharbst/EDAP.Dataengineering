from typing import Any

import requests
from config.settings import Settings


class JiraClient:

    def __init__(self, settings: Settings) -> None:
        self.base_url: str = settings.jira_base_url.rstrip("/")
        self.session = requests.Session()
        self.session.auth = (settings.jira_email, settings.jira_api_token)

        self.session.headers.update({"Accept": "application/json"})
        self.timeout: int = 30

    def _get(self, endpoint: str, params: dict[str, Any] | None = None) -> Any:
        url = f"{self.base_url}{endpoint}"

        response = self.session.get(url, params=params, timeout=self.timeout)
        response.raise_for_status()

        return response.json()

    def _get_all_pages(self, endpoint: str) -> list[dict[str, Any]]:
        results: list[dict[str, Any]] = []
        start_at = 0

        while True:
            params = {"startAt": start_at, "maxResults": 100}

            page = self._get(endpoint, params=params)
            values = page["values"]
            results.extend(values)

            if page["isLast"]:
                break
            if not values:
                raise ValueError("Unexpected empty page during pagination.")

            start_at += len(values)

        return results


    def get_current_user(self) -> dict[str, Any]:
        return self._get("/rest/api/3/myself")

    def get_projects(self) -> list[dict[str, Any]]:
        return self._get_all_pages("/rest/api/3/project/search")

    def get_changelog(self, issue_id_or_key: str) -> list[dict[str, Any]]:
        return self._get_all_pages(f"/rest/api/3/issue/{issue_id_or_key}/changelog")

    def _post(self, endpoint: str, payload: dict[str, Any]) -> Any:
        url = f"{self.base_url}{endpoint}"
        response = self.session.post(url, json=payload, timeout=self.timeout)
        response.raise_for_status()
        return response.json()        

    def search_work_items(self, jql: str) -> list[dict[str, Any]]:
        payload: dict[str, Any] = {"jql": jql, "maxResults": 50,
            "fields": ["summary", "project", "issuetype", "status", "resolution",
                    "priority", "created", "updated", "resolutiondate"]}

        results: list[dict[str, Any]] = []
        seen_tokens: set[str] = set()

        while True:
            page = self._post("/rest/api/3/search/jql", payload)
            results.extend(page["issues"])

            if page["isLast"]:
                break

            token = page.get("nextPageToken")

            if not isinstance(token, str) or not token or token in seen_tokens:
                raise ValueError("Missing or repeated pagination token.")

            seen_tokens.add(token)
            payload["nextPageToken"] = token

        return results
    