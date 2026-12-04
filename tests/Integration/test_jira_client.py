import pytest
from config.settings import Settings
from extract.jira_client import JiraClient
from transform.change_event_transformer import transform_change_entry
from transform.project_transformer import transform_project
from transform.work_item_transformer import transform_work_item


@pytest.fixture(scope="module")
def jira_client() -> JiraClient:
    return JiraClient(Settings())


def test_jira_authentication(jira_client: JiraClient) -> None:
    user = jira_client.get_current_user()

    assert isinstance(user["accountId"], str)
    assert user["accountId"]

def test_jira_project_extraction(jira_client: JiraClient) -> None:
    projects = jira_client.get_projects()

    assert any(project["key"] == "SCRUM" for project in projects)
    assert all(transform_project(project) is not None for project in projects)

def test_jira_work_item_extraction(jira_client: JiraClient) -> None:
    raw_items = jira_client.search_work_items("project = SCRUM")
    work_items = [transform_work_item(item) for item in raw_items]

    assert len(work_items) > 0
    assert any(item.jira_issue_id == "10000" for item in work_items)
    assert all(item.jira_issue_key.startswith("SCRUM-") for item in work_items)

def test_jira_changelog_extraction(jira_client: JiraClient) -> None:
    jira_issue_id = "10000"
    raw_changelog = jira_client.get_changelog(jira_issue_id)

    events = [
        event
        for entry in raw_changelog
        for event in transform_change_entry(jira_issue_id, entry)
    ]

    assert len(events) > 0
    assert all(event.jira_issue_id == jira_issue_id for event in events)
    assert any(event.field_name == "status" for event in events)