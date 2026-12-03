from dataclasses import dataclass

@dataclass
class ProjectData:
    jira_project_id: str
    jira_project_key: str
    name: str