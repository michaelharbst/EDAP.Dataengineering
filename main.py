from config.settings import Settings
from extract.jira_client import JiraClient
from database.db_client import DatabaseClient
from etl_pipeline import run_etl_pipeline
from synthetic_pipeline import run_synthetic_pipeline

def main() -> None:
    settings = Settings()
    jira_client = JiraClient(settings)
    db_client = DatabaseClient(settings)

    # run_etl_pipeline(jira_client, db_client, "project = SCRUM")
    run_synthetic_pipeline(db_client)

if __name__ == "__main__":
    main()