# EDAP — Project Status & Handover

**Last updated:** 2026-12-04 · End of day 3 · Synthetic scenario design agreed

## Current milestone

The Engineering Data Integration & Analytics Platform (EDAP) has a working Jira Cloud → Python ETL → SQL Server pipeline. Extraction, pagination, runtime validation, typed transformation, transactional loading and sequential-import idempotency are implemented. The pipeline has been exercised with Jira Tasks and a Story, including new items and status changes.

The developer reported **141 passing automated tests**: 134 unit tests, 4 Jira integration tests, 2 SQL integration tests and 1 ETL end-to-end test. The test implementation was reviewed on GitHub; the remote review did not execute the tests independently.

Relevant Jira milestones: EDAP-17–24 (ingestion baseline), EDAP-71–74 (test strategy and ingestion tests). EDAP-77 is only partially covered: the full-stack end-to-end flow remains outstanding. Consult Jira for authoritative task status.

## Resume here

**Next task: EDAP-29 — Implement and validate the first configuration model (`ProjectConfig`).** Functional scenarios are agreed; implementation and the first Red test have not been confirmed. Start with `synthetic/scenario_config.py` and `tests/unit/test_scenario_config.py`. Parse a dictionary into a typed dataclass; use date values with an exclusive end date, separate work item and expected delivery counts, stable project identity and a fixed seed.

1. EDAP-29: complete the JSON configuration design and representative validation tests. Define small deterministic fixtures with known expected outcomes and four configurable demo scenarios.
2. EDAP-30–32: generate work items and historical status changes, deviations and reopened items; support reproducibility with an explicit seed and reference date. Decide synthetic dataset identity and how to reuse the existing canonical models and loaders safely.
3. EDAP-25: add basic logging and error handling before expanding operational complexity.
4. EDAP-35–40, EDAP-75: reconstruct status sequences, calculate individual and aggregated Time in Status, define expected workflows, detect deviations and reopened items; verify results with known fixtures.
5. Continue the ASP.NET Core API, security, configuration CRUD, React UI and full-stack integration. Protect the core MVP; forecasting, alerts and advanced visualizations remain flexible scope.

## Agreed synthetic scenarios and analysis scope

- Four projects: Healthy (95–100% annual delivery, low variation, hidden low-priority waits); Bottleneck (65–80%, persistent review delay); Unstable (90–100%, alternating good and poor periods, blocking/rework); Improving (90–100%, falling P50/P85 lead time). These are illustrative calibration targets, not measured results.
- One independent-work-item generator: lognormal durations, priority factors, blocking field changes, exceptional waits, rework, skipped steps, reopened and open items; calendar-period performance factors, fixed dates and seed. No sprint, capacity, queue or dependency simulation. Duration alone does not guarantee a throughput difference.
- Initial reference: 1,000 expected annual deliveries per project; generated item count is separate. Done means production-ready or in production; compare calendar-time delivery against each team's own expectations, not cross-team Story Points. Feature/epic hierarchy and scope discovery are deferred. Expected-delivery persistence and precise metric semantics are still open.
- Analyze one or more projects using pooled observations, retaining project/source identity. Conformance uses each project's own workflow; status aggregation requires comparable definitions. Keep synthetic and live sources clearly distinguishable.
- MVP: four synthetic projects, Time in Status, Process Conformance, project selection/aggregation, API/security, configuration CRUD and UI. Delivery trends, drill-down and filters are should-have, blocking analytics and forecasting optional. Jira export deferred.
- Configuration groups proposed: ProjectConfig, WorkflowConfig, DurationConfig, PriorityConfig, BehaviorConfig. Resolve synthetic identity and shared loading before inserting synthetic data.
- Provisional schedule: days 4–5 generation, 5–6 analytics, 7–8 API/security, 8–9 React, 9–10 integration, day 10 documentation/demo. Protect early vertical integration; reduce optional scope if capacity is tight.

## Architecture and implementation map

- **Python**: `extract/`, `transform/`, `models/`, `load/`, `etl_pipeline.py`, `main.py`, `tests/`. `main.py` is the composition root and calls `run_etl_pipeline()` once. Extract and transform finish before loading starts. Analytics will operate independently on persisted data.
- **SQL Server**: shared canonical data. EF Core in the C# project owns schema and migrations; Python uses parameterized SQL via pyodbc. Core tables: DataSources, Projects, WorkItems, ChangeEvents, AnalysisProfiles; Identity schema is established, application security is not complete.
- **Identity**: internal integer primary keys for relationships; unique source-scoped project and work item identities; change event identity is `(WorkItemId, JiraChangelogId, ChangeIndex)`. A composite project/source foreign key protects source consistency.
- **Loading**: Jira DataSource lookup by normalized base URL; project and work item upsert; append-only change events. In-memory dictionaries map source IDs to database IDs. One transaction per MVP import; the loader orchestrator owns commit, rollback and connection lifetime. Individual loaders borrow the connection.
- **Scope**: import all available work items and history within the selected project scope (JQL is an extraction parameter); defer analytical filtering to analysis. Current entry point uses `project = SCRUM`. Project metadata extraction currently retrieves all visible projects.

## Development and testing conventions

- Work in small, independently verifiable steps. Keep code compact and readable, use explicit type hints and runtime validation at external data boundaries. Prefer pure functions for transformations and analysis; use classes where state or behavior warrants them.
- Use dependency injection without unnecessary containers. Make dependency creation, injection and resource ownership explicit.
- TDD for new functionality: Red → Green → Refactor. Existing ETL tests are retrospective regression tests. Prefer many fast independent unit tests, a few risk-based integration tests and 1–2 core end-to-end tests. No arbitrary coverage target or specialized performance tests without a concrete need. If time is tight, time-box validation and tests: retain representative cases and critical boundaries (data integrity, numerical/temporal correctness, reproducibility, transactions and access control); defer redundant permutations and low-risk edge cases. Keep existing tests and TDD.
- From the Python repository root, with the virtual environment active: `python -m pytest tests/unit -v` for isolated tests; `python -m pytest -v` for the full suite. Live integration tests require configured Jira and SQL Server access. SQL integration fixtures roll back test inserts; the ETL end-to-end test deliberately commits real Jira data to the development database. A live test failure may reflect source data, configuration or availability rather than a code regression.
- Keep credentials in local environment configuration; never commit `.env`, API tokens or private data. Use the README for installation instructions when available.

## Known limitations and deferred work

- Intermittent local SQL Server Shared Memory login timeout (ODBC 08001/258); restart helped, root cause not established. Track under EDAP-27. No blind retries of database writes.
- Sequential imports only: source registration does not yet have a unique URL constraint; concurrent import safety, incremental loading and checkpoints are deferred (EDAP-26–28).
- Existing change events are reused without checking for changed historical payloads; stable changelog item ordering is an MVP assumption. Story Points extraction is not implemented; updates preserve existing values.
- Current ETL prints progress counts rather than structured import diagnostics (EDAP-25). Deleted/moved-out-of-scope items are not reconciled automatically.
- Synthetic source identity and shared loading integration remain to be designed. Existing historical data must remain distinguishable from synthetic data.
- GitHub Actions / CI (EDAP-79) is deferred; start with unit tests on push and pull request. No CI workflow has been established yet.
- Documentation commit ba22fb8 also modified `test_validation.py`; uppercase `tests/Integration/` remains a housekeeping item. No subsequent independent test run is recorded. The last verified commit includes JQL page size 50 and an exception for unexpected empty non-final offset pages.

## References and sources of truth

- [EDAP.Dataengineering](https://github.com/michaelharbst/EDAP.Dataengineering) — implementation and tests.
- [EDAP.Api](https://github.com/michaelharbst/EDAP.Api) — C# API and EF Core schema.
- [ETL milestone commit](https://github.com/michaelharbst/EDAP.Dataengineering/commit/76dd9d174840660007c57ac45705b79efbd09ae8)
- [Test baseline commit](https://github.com/michaelharbst/EDAP.Dataengineering/commit/5522a46a7ee29570d7733c3ef9ce0b4e147c515c)
- Jira EDAP backlog — task details, priorities and authoritative progress.
- [`docs/EDAP_Design_Decisions.docx`](docs/EDAP_Design_Decisions.docx) — architecture decisions, rationale and trade-offs (v0.7 prepared for the next documentation commit).

This is a lightweight handover, not a duplicate backlog or architecture specification. Refresh at significant milestones or the end of a development day. Before resuming, check the latest code and Jira status; this snapshot may be stale.
