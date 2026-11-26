# Mini V2 runtime contracts

## One analytical boundary

Public `QuerySpec` forbids extra fields and raw SQL. Metrics/operations/statuses are enums; geographies are bound parameters, rows are limited to 1..240. Periods use explicit year/quarter/half-year/month. SQLite is opened read-only with query_only and a progress deadline. Source identity, publisher, geography, definition, unit and frequency partition the windows. Approved rows also require a healthy/current source, exact retained quote, finite values and matching retained original SHA-256. The original quoted rent unit is retained; an unstated annual denominator is not normalized from convention.

`comparison_status` is `COMPARABLE`, `NO_PREVIOUS_PERIOD`, `MISSING_PERIOD`, `UNSUPPORTED_FREQUENCY` or `PENDING_REVIEW`. Only COMPARABLE emits absolute/relative changes. Percentage values change in percentage points; zero bases have no relative growth. Rolling means require four consecutive approved inputs; source conflicts are withheld. Rank requires matched source/definition/unit/period peers; a single peer has no rank. Coverage is an evidence inventory, not a market conclusion.

Internal report history uses the most recent 24 records per compatible series, bounded to 10,000 rows per metric. An exact observation lookup independently rechecks a signal or model claim and never uses a display-history limit as a validity decision.

## Tool protocol

The eight Python domain packages share `app/tools/registry.py`. Each registration has input/output schemas, permission, timeout metadata, evidence requirements and error codes. The shared output is:

```json
{"tool_name":"query_market_metrics","status":"SUCCESS","data":{"rows":[]},"evidence_ids":[],"warnings":[],"duration_ms":0}
```

Statuses are SUCCESS, PARTIAL, INSUFFICIENT_EVIDENCE, NOT_COMPARABLE and ERROR. Success means the tool executed, not that business evidence is sufficient. Errors include INVALID_INPUT, PERMISSION_REQUIRED, EVIDENCE_UNAVAILABLE and TOOL_FAILED. No registered approval, arbitrary SQL, shell or arbitrary-URL tool exists. Collection, monitor and report writes require server-granted permissions. Mutation retries are never implicit. Agent messages contain bounded valid JSON records and evidence IDs for the returned subset; original tool traces remain local.

The native SDK uses these schemas directly. `python -m app.tools.mcp_adapter` provides a separately tested JSON-RPC stdio initialize/ping/tools/list/tools/call adapter over the same dispatcher, read-only by default. It is not an external MCP deployment.

## Browser/API contract

- GET `/api/analytics`: QuerySpec-backed structured query.
- GET `/api/dashboard/overview`: filters, period/range basis, observations, latest KPIs, comparable submarkets, coverage matrix, events, sources and last monitor. Filters: geography, metric, time_range, start_period, end_period, grade, source and status. Default status is APPROVED.
- GET `/api/dashboard/kpis|trends|submarkets|coverage|events`: relevant subset of the same response, retaining filters and integrity failures.
- POST `/api/agent/ask` aliases the existing `/api/ask`: existing job/agent/conversation lifecycle and CSRF/auth boundary. `market_context` is typed scope and selected evidence, not an approval or permission instruction.
- GET `/api/jobs/{id}`: existing asynchronous progress/result polling. UI states are loading/researching/completed/failed; no second scheduler, queue or streaming protocol was introduced.
- GET `/api/agent/conversations/{id}`: same owner check as the original conversation endpoint.
- POST `/api/monitor/run`: existing explicit monitor action. GET `/api/monitor/status|runs|signals`: persisted monitoring state. The signals endpoint exposes verified metric changes; SOURCE_UPDATE is not promoted to a verified market signal.
- POST `/api/reports`: save a source-linked briefing from an existing successful agent run. GET `/api/reports` and `/api/reports/{id}`: saved history/object and current evidence warning. `/reports/{id}` renders the shared HTML. PDF aliases retain the existing export path.

Chart clicks open exact source text, unit, observation period, publication and collection dates, review status and retained original link. Ask links include selected geography/metric/period/document IDs. Subsequent explicit query scope takes precedence. Pending figures require explicit inspection mode; no-data/error states never synthesize chart values. Irregular Bank Rate effective dates use a time-scaled step series; missing regular periods break lines.

## Monitoring, report and notification events

London date plus morning/evening is the durable schedule slot identity. A slot is claimed before executing and records its run and SUCCESS/PARTIAL/FAILED. CLAIMED/failed slots require inspection rather than an automatic second send after an ambiguous crash. Monitor runs persist source count/successes, baseline, newly indexed versions/events, verified signals, report and notification status. Baseline discovery and publication/event dates remain distinct.

Metric signals are ACTIVE or INVALIDATED. Original corruption, withdrawn review, stale source, conflict or incompatible history withdraws the signal. Source updates are separate informational records. AI final validation rechecks originals and numeric SQL eligibility; source-linked interpretations remain drafts requiring review.

Reports distinguish `coverage_status` (source collection), `generation_status` (currently PARTIAL or INSUFFICIENT_EVIDENCE) and `ai_status` (NOT_REQUESTED or DRAFT_REVIEW_REQUIRED). CURRENT_EVIDENCE_CHECKED in the read API refers to source currency only. It is not semantic approval. Missing eligible quantitative evidence is not relabeled SUCCESS because HTML was saved.

Before notification delivery, all report dependencies are checked again, including observations outside the visible source list. Changed evidence yields WITHHELD_EVIDENCE_CHANGED. Notifications persist report/channel/recipient identity before sending. Local acceptance uses ACCEPTED_TEST_ONLY and repeat DEDUPLICATED. External production sending remains gated by configured recipients, a transport-bound successful test and explicit opt-in. SMTP acceptance does not prove inbox delivery or reading.
