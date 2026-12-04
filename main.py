from config.settings import Settings
from extract.jira_client import JiraClient
from load.db_client import DatabaseClient
from etl_pipeline import run_etl_pipeline


def main() -> None:
    settings = Settings()
    jira_client = JiraClient(settings)
    db_client = DatabaseClient(settings)

    run_etl_pipeline(jira_client, db_client, "project = SCRUM")


if __name__ == "__main__":
    main()