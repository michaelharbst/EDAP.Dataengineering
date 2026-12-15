# EDAP — Project Status & Handover

**Updated:** 15 December 2026  
**Milestone:** Code Complete declared 14 December; documentation and demonstration preparation in progress.

## Delivered scope

EDAP integrates Jira Cloud with a Python ETL and analytics engine, shared SQL Server persistence, ASP.NET Core Web API and a React frontend. It provides authenticated project imports, import statistics and history, configurable expected workflows, Cycle Time, individual and aggregated Time in Status, and process conformance. Admin and Analyst roles are enforced by the API. Six reproducible synthetic projects (three with 100 items and three with 1,000) support demonstrations independently of live Jira data.

## Repositories and installation

- [EDAP.Api](https://github.com/michaelharbst/EDAP.Api): primary application, EF Core schema, React frontend and overall installation README. Code baseline: `1f1d41d`.
- [EDAP.Dataengineering](https://github.com/michaelharbst/EDAP.Dataengineering): Jira extraction, transformation, transactional SQL loading, synthetic data and analytics. Configuration/demo baseline: `0832121`.
- Clone both repositories and follow the primary README. Use local User Secrets for the administrator and `.env` for Python configuration. `.env.example` contains placeholders for synthetic-only usage. Never commit real tokens or credentials.

## Verification

The developer reported 217/217 Python tests passing after renewing the Jira token. This is not an independent rerun of the final repository. Unit tests are isolated; full integration/E2E execution requires compatible SQL Server and Jira fixtures and may write data. API and UI behaviour were exercised manually; final negative Analyst authorization checks and dedicated new regression tests were deferred. Fresh installation on a separate machine has not been verified.

## Known limitations and deferred improvements

- Full import rather than incremental synchronization; no retry/checkpoint recovery. Missing work items are retained. Historical events are append-only under stable identifiers.
- Fixed supported workflow status names/order; Done is the completion convention. One editable default workflow per project. No pooled department metrics or forecasting.
- Seeded generator uses predefined scenarios, not a configuration UI or discrete-event simulation.
- In-memory analysis cache and bounded subprocess concurrency; no end-to-end request cancellation. Individual work item selection is not preserved across tabs.
- Local prototype: no enterprise identity, per-project permissions, production deployment, CI or comprehensive load/security testing.

## Documentation and presentation

The approved project proposal remains the historical baseline. The updated design record, architecture/data model, functional/software design, navigation/UI design and testing record describe the delivered implementation. README drafts have been placed locally; final documentation commit and links still need confirmation. Jira is the source of truth for individual planning tasks; reconcile task statuses against delivered scope rather than marking deferred items complete.

Next: finish Jira planning closeout and prepare the English Teams presentation (17–18 December, 15–20 minutes). Create a separate Jira DEMO project and seed work items for a live first import; do not import it into EDAP before the demonstration. Capture real screenshots of Cycle Time with drill-down, Process Analysis, Administration and import history for both READMEs and portfolio use. Rehearse, time the demo and retain a screenshot fallback. No further application development unless a critical defect is found.
