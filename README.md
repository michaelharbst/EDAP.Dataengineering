# EDAP — Data Engineering & Analytics

This repository contains the Python data engineering and analytics components of the Engineering Data Integration & Analytics Platform (EDAP). It extracts Jira Cloud work items and changelogs, transforms them into a relational data model and calculates engineering delivery metrics from persisted status histories.

The [EDAP.Api repository](https://github.com/michaelharbst/EDAP.Api) contains the ASP.NET Core API, EF Core migrations, authentication and React frontend. Start with its README for the complete application installation.

## Capabilities

- Jira Cloud REST API v3 integration using email/API-token authentication.
- Offset pagination for project and changelog extraction; token-based pagination for JQL issue search.
- Runtime validation and typed transformation of external payloads.
- Parameterized SQL, transactional imports and sequential-import idempotency.
- Import statistics for new, updated, unchanged and missing work items.
- Reproducible synthetic datasets with different review durations, open-item probabilities and workflow deviations.
- Status-history reconstruction, cycle time, Time in Status, percentiles and process conformance.
- JSON command-line interfaces consumed by the C# backend.

## Data flow

```mermaid
flowchart LR
    J[Jira Cloud] --> E[Extract and paginate]
    E --> T[Validate and transform]
    T --> L[Transactional loaders]
    S[Synthetic generator] --> L
    L --> D[(SQL Server)]
    D --> H[Reconstruct status histories]
    H --> A[Analytics]
    A --> O[JSON output to ASP.NET Core]
```

### Extraction and loading

The live importer validates access to Jira, retrieves visible project metadata, selects the requested project, retrieves its work items using JQL and retrieves each item's changelog. Extraction and transformation complete before the database loading transaction begins.

The database uses internal relational identifiers and source-scoped Jira identifiers. Project and work item records are upserted; change events are identified by work item, changelog ID and change index and reused when they already exist. The loader owns the transaction and rolls back on failure. Synthetic data uses the same canonical models and loaders but a separate data source.

Import statistics compare incoming issue IDs with existing IDs in the target project. New IDs are counted as new; common IDs with a different source update timestamp are counted as updated; the remainder are unchanged. IDs absent from the incoming result are reported as missing and retained. The API's import history is written by the C# layer, not by the standalone Python CLI.

## Repository structure

```text
analytics/       Status reconstruction, durations, statistics and conformance
config/          Environment configuration
database/        Database connection, readers and loaders
extract/         Jira REST client and pagination
models/          Typed canonical data and analysis results
synthetic/       Deterministic work item and changelog generator
transform/       Jira payload validation and transformation
tests/           Unit, integration and ETL end-to-end tests
docs/            Design decision documentation
main.py          Synthetic generation entry point
run_import.py    Jira import CLI
run_analysis.py  Analytics CLI
etl_pipeline.py  ETL orchestration
synthetic_pipeline.py  Synthetic scenario configuration and loading
```

## Local setup

Requires Python, SQL Server, an installed Microsoft SQL Server ODBC driver and the database schema managed by EF Core in EDAP.Api. Python 3.12 is a suggested starting version; choose a version compatible with `requirements.txt`.

From this repository root in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
.\.venv\Scripts\Activate.ps1
```

Activation is optional if you invoke `.\.venv\Scripts\python.exe` directly instead of `python`.

Configure the database in `.env`:

```dotenv
JIRA_BASE_URL=https://example.atlassian.net
JIRA_EMAIL=user@example.com
JIRA_API_TOKEN=not-configured
DB_SERVER=localhost\SQLEXPRESS
DB_NAME=EDAP
DB_DRIVER=ODBC Driver 17 for SQL Server
```

All six settings are required by the current configuration loader. The placeholder Jira values are sufficient for synthetic generation and local analytics. Live import requires valid Jira credentials and project access. Never commit `.env` or real tokens. SQL connectivity uses Windows Authentication; the SQL instance and database must match the API configuration.

Apply the EF Core migrations using the [complete installation guide](https://github.com/michaelharbst/EDAP.Api) before generating data or running database-dependent tests.

## Synthetic data

```powershell
python main.py
```

The configured scenarios generate three projects with 1,000 work items and three smaller versions with 100 work items each:

| Scenario | Large key | Small key | Baseline review median (days) | Open probability | Skip-review probability | Seed |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| Healthy Team | HEALTHY | HEALTH | 1 | 5% | 2% | 42 |
| Bottleneck Team | BOTTLENECK | BOTTLE | 12 | 25% | 5% | 43 |
| Unstable Team | UNSTABLE | UNSTAB | 3 | 10% | 25% | 44 |

Durations are sampled from a lognormal distribution; priority factors affect To Do and review durations. Open and skipped-step probabilities are generator inputs, not guaranteed realized percentages. Work item creation dates and random seeds are fixed for reproducibility. The Unstable scenario illustrates skipped workflow steps rather than a time-varying capacity simulation. The generator does not currently produce reopened histories.

The scenario list is defined in `synthetic_pipeline.py`. Unchanged scenarios can be regenerated sequentially without duplicating work items or change events. Use new project keys when changing scenario parameters materially: existing historical events are reused, not rewritten, and reducing the configured work item count does not delete existing data.

## Command-line interfaces

Run from the repository root with the virtual environment active.

### Jira import

```powershell
python run_import.py --project-key SCRUM
```

Replace `SCRUM` with an accessible project key in your configured Jira Cloud site. The script prints JSON import counts to standard output and progress messages to standard error. Invalid or inaccessible project keys fail rather than silently importing an empty project set. This command does not create an API import-history record.

### Analytics

The `--project-id` argument is the internal SQL Server `Projects.Id`, not a Jira project key. Find an ID using SQL Server tools:

```sql
SELECT Id, JiraProjectKey, Name FROM Projects ORDER BY Id;
```

Replace `123` and the example work item key below with actual values from the same project.

```powershell
python run_analysis.py --project-id 123 --analysis cycle-time --measurement cycle
python run_analysis.py --project-id 123 --analysis time-in-status --working-days-only --completion-filter completed
python run_analysis.py --project-id 123 --analysis individual-time-in-status --work-item-key HEALTH-1
python run_analysis.py --project-id 123 --analysis process-conformance --expected-workflow "To Do" "In Progress" "In Review" "Done"
```

The analysis CLI emits JSON. Optional flags include `--reopened-only` for aggregated Time in Status, `--completion-filter completed|all|open` and `--working-days-only` for duration measurements.

## Analytical methodology

### Cycle time and alternative measurements

Only items currently in `Done` with a usable start and completion timestamp are included. Completion is the last observed transition to `Done`.

| Measurement | Starting point |
| --- | --- |
| `cycle` | First observed transition into In Progress |
| `todo` | Creation if initially in To Do, otherwise first transition into To Do |
| `backlog` | Work item creation |
| `rework` | First observed transition out of Done |

P50 and P85 summarize the distribution of included work item durations. Calendar durations are measured in days; weekday durations include the elapsed portions of Monday through Friday (24-hour days, UTC for persisted histories), not business-hour schedules or public holiday calendars.

### Time in Status

Status changelogs are ordered and reconstructed into consecutive intervals. The analysis validates transition consistency and current status. Repeated visits to the same status are summed for each work item before aggregation. Open intervals are measured to the observation time, except the open terminal Done interval, which is excluded.

Mean, P50 and P85 for each status are calculated from work items that visited that status, not from all items with unvisited statuses treated as zero. Total workflow duration is calculated separately for each item by summing non-Done status durations, then aggregating the item totals. Therefore, the sum of individual status medians need not equal the median total workflow duration. Closed visits to Done can appear in individual Time in Status, but are excluded from the aggregate workflow total.

### Process conformance

The observed sequence of status intervals is compared with the configured expected sequence:

| Classification | Meaning |
| --- | --- |
| Compliant | Exact match of the expected sequence |
| Incomplete | A proper prefix of the expected sequence |
| Deviation | Any other sequence, including skipped or repeated steps |

An item is identified as reopened when a previous interval is in the final status. Reconstructed histories that fail validation are excluded from the aggregated Time in Status and conformance calculations. Conformance is a sequence comparison, not a judgment of whether a deviation was justified or harmful.

## Tests

```powershell
python -m pytest tests/unit -q
```

Unit tests exercise transformation, validation, history reconstruction, duration calculations, statistics, synthetic generation, conformance and serialization.

Database integration tests require an initialized SQL Server test/development database and environment settings:

```powershell
python -m pytest tests/Integration/test_sql_loading.py tests/Integration/test_project_reader.py -q
```

The full suite also includes Jira integration tests tied to the original development fixtures (`SCRUM` and issue ID `10000`). The ETL end-to-end test performs committed live imports. Use a dedicated test database, not production data. Without the matching Jira fixtures, the full suite may fail even when the code is working as intended.

```powershell
python -m pytest -q
```

The last developer-reported full-suite result was 217 passing tests after renewing the Jira API token. Recent import-statistics and filtered-reader changes were primarily reviewed and exercised manually; there is no claim of full regression coverage or independent clean-environment verification.

## Design decisions and limitations

- SQL schema ownership remains with EF Core in EDAP.Api.
- Sequential full-project imports are supported; incremental extraction, retries/checkpoints and generalized concurrent-import safety are deferred.
- Missing items are retained, and already loaded historical event payloads are not reconciled if the source changes them.
- Story points are not extracted by the current Jira client.
- Analysis assumes consistent status names and usable change histories. Arbitrary Jira workflows and status-name mapping are outside the prototype scope.
- Synthetic datasets illustrate distributions and process patterns; they do not model dependencies, sprint capacity, throughput targets or real team performance.
- CLI processes are started by the API on demand rather than hosted as a separate long-running Python service.

See the [design decision document](docs/EDAP_Design_Decisions.docx) for historical rationale. Implementation and current README take precedence where early design proposals differ from the final prototype.
