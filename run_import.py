import argparse
import re
import json
import sys
from contextlib import redirect_stdout

from config.settings import Settings
from extract.jira_client import JiraClient
from database.db_client import DatabaseClient
from etl_pipeline import run_etl_pipeline


def main() -> None:
    parser = argparse.ArgumentParser(description="Import Jira project data.")
    parser.add_argument("--project-key", required=True, help="Jira project key")

    args = parser.parse_args()
    project_key = args.project_key.strip().upper()

    if not re.fullmatch(r"[A-Z][A-Z0-9_]{0,99}", project_key):
        parser.error("Invalid Jira project key.")

    settings = Settings()
    jira_client = JiraClient(settings)
    db_client = DatabaseClient(settings)

    jql = f'project = "{project_key}"'

    with redirect_stdout(sys.stderr):
        jira_client.get_current_user()
        statistics = run_etl_pipeline(jira_client, db_client, jql, project_key)

    print(json.dumps(statistics))


if __name__ == "__main__":
    main()