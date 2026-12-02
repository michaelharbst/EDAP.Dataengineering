from config.settings import Settings
from extract.jira_client import JiraClient

settings = Settings()
jira_client = JiraClient(settings)

projects = jira_client.get_projects()

for project in projects["values"]:
    print(
        project["id"],
        project["key"],
        project["name"]
    )

user = jira_client.get_current_user()

# print("Jira authentication successful")
# print("Display name:", user["displayName"])