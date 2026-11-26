# DeepInsight Mini — live Railway delivery

Public application: https://deepinsight-mini-web-production.up.railway.app

This release deploys `D:\deepinsight-mini`. Lite and Radar are separate products.
The existing workspace returned `HOBBY`; the operator explicitly authorized using
that existing plan after the discrepancy with the requested Free plan was shown.
No subscription upgrade was performed. Resource usage can be billable on that plan.

## Deployment identity

| Item | Value |
|---|---|
| Project | deepinsight-mini |
| Project ID | 7d5ba219-cc57-440f-a974-e884ab4c7179 |
| Service | deepinsight-mini-web |
| Service ID | 61a6dacb-9f2c-47ce-8752-3e3b0e89de8e |
| Environment | production |
| Persistent volume | d0e4018a-307d-4934-bb77-3c78ef783917 |
| Mount / provisioned size | /persist / 500 MB |
| Runtime limits | 0.5 GB memory, 1 vCPU, one replica |
| Final deployment | 98743446-d894-4815-871a-92c2faf5f77f |
| Launch command | python -m app.railway_runtime |
| Web process | uvicorn app.main:app, 0.0.0.0:$PORT, one worker |
| Scheduler process | python -m app.monitoring.scheduler |

The application access code is in the **ignored local private file**
`data/private/railway/site-access.txt`. It is an application login credential,
not a provider API key. Share it separately with an authorized assessor. Provider
keys are never required in the assessor's browser when workspace connections are used.

## Storage and security

SQLite, raw originals, session identity, encrypted user keys and attachments live
under `/persist/data`; generated HTML and email bodies live under `/persist/output`.
An initial public seed is copied only if the persistent database does not exist.
An existing database is never replaced by a deployment seed.

The upload is curated: application code, configuration, locked runtime dependencies,
and public source snapshots. Local conversations, personal uploads, credential
vaults, `.env`, caches and logs are excluded. Both provider keys were checked
against packaged file bytes, with zero matches. The upload file manifest identifies
the actual deployed working tree; it is not represented as a clean Git commit.

Public login, trusted host, same-origin/CSRF checks, encrypted owner-bound key and
attachment storage, daily request/token budgets, approved endpoint restrictions,
and evidence publication rules remain enabled. Linux uses authenticated Fernet
encryption and permissions 0700/0600 for vault directories/files. Keep
`MINI_VAULT_KEY` stable across rebuilds and restarts. Losing or changing it makes
existing encrypted keys unreadable; restore the original master key before recovery.

## Environment contract (values redacted)

| Variable | Configured purpose |
|---|---|
| MINI_API_KEY | secret workspace ToAPIs credential |
| MINI_BASE_URL | https://toapis.cn/v1 |
| MINI_MODEL | gpt-5.6-terra |
| MINI_THINKING | low for the initial workspace selection |
| MINI_VAULT_KEY | secret persistent Linux encryption master key |
| MINI_ADMIN_TOKEN | secret application login code |
| MINI_PUBLIC_HOST | deepinsight-mini-web-production.up.railway.app |
| MINI_PUBLIC_URL | public HTTPS origin |
| MINI_DATA_DIR | /persist/data |
| MINI_OUTPUT_DIR | /persist/output |
| MINI_PERSIST_ROOT | /persist |
| MINI_REQUIRE_VOLUME | 1 — reject startup without the configured mount |
| MINI_MAX_JOBS | 1 — bounded background work queue |
| MINI_TUNNEL_DNS | 0 — use normal cloud DNS |
| MINI_DAILY_REQUESTS | 150 |
| MINI_DAILY_TOKENS | 400000 |
| PORT | 8080 |
| TZ | Europe/London |

Official DeepSeek was also saved into the encrypted **workspace vault** after
its real cloud check. Authenticated users can select either workspace provider,
or save their own key in **Settings & API keys**. A key is never returned by the API.

## Executed acceptance evidence

Evidence directory: `output/evidence/railway/`.

1. Actual London briefing: SUCCESS, 8 executed tools; unsupported draft claims withheld.
2. West End vacancy evidence request: SUCCESS, 4 tools; no invented reviewed figure.
3. Same-conversation occupier follow-up: SUCCESS, 3 tools, retained conversation context.
4. Actual collection: 7/7 healthy sources, SUCCESS, zero new documents/events and
   zero approved metric changes. Real AI report generated. A separate explanation
   used 2 tools and correctly withheld unsupported market conclusions.
5. London 08:00/18:00 preferences saved. An actual APScheduler date trigger in an
   isolated cloud database clone completed real collection, AI and HTML reporting.
   It did not consume the production morning slot. Natural 08:00/18:00 runs were
   not claimed to have occurred before their scheduled times.
6. On-demand HTML report generated, fetched over HTTPS, and rendered in a browser.
7. Actual Railway service restart: database counts, all retained original hashes,
   HTML file hashes, encrypted provider files, session secret and schedules matched.
   The existing browser session and personal provider profile remained usable.
8. Real invalid-key catalog request returned upstream HTTP 401 through a safe API
   error. Real cloud SDK request with a 1 ms deadline produced APITimeoutError and
   retained evidence. Oversized request/field controls rejected input. Oversized
   output used an explicitly **synthetic fixture** through the production packer
   and answer schema; this is not a claim of an observed oversized model response.
9. Actual public browser: 19 px composer, personal key saved and catalog refreshed,
   real Gemini and Claude checks, uploaded text read by GPT with 4 actual tools and
   exact attachment phrase, SQL dashboard filters, evidence drilldown, desktop and
   390 px mobile screenshots; zero browser page errors.
10. The five application pages and generated report were checked for Chinese
    user-facing text. Application pages, errors and reports tested were English.

Provider checks from Railway succeeded for `gpt-5.6-terra`,
`gemini-2.5-flash-official`, `claude-haiku-4-5`, and official `deepseek-flash`.

Full local regression: `python -m pytest -q` → **94 passed**. One upstream
Starlette TestClient deprecation warning remains. Deployment helpers passed Ruff;
`openspec validate railway-deployment --strict` passed. The final evidence-gate
and report-status update received another full 94-test regression and independent
review before upload.

## Evidence limits and operating boundaries

There are 101 collected observations and zero human-approved numeric observations.
Default confirmed charts and numeric conclusions therefore remain withheld.
The dashboard can explicitly display **collected source figures for inspection**,
including source, period and review state; those figures are not approved analysis.
Single-period office observations are snapshots, not invented historical trends.
Macro series have retained history. Dedicated Canary Wharf, Midtown/Fringe and
direct hybrid-working coverage remain incomplete and are marked unavailable.

External notifications are disabled: no real recipient or external sending
authorization was supplied. Local capture/deduplication is covered by tests;
delivery to an external mailbox is not claimed. PDF work remains paused, and the
cloud image deliberately omits browser/PDF tooling. Submit HTML reports.

The scheduler is independent of HTTP requests, supervised in the same service,
and uses a lock plus persistent date/slot claims. Keep one replica. A healthy web
response alone is not proof that scheduled monitoring completed; inspect Monitor,
scheduled receipts, source health and notification status. The controlled scheduler
acceptance is the direct execution evidence for this deployment.

## Repeatable commands

Run commands from the Mini repository using its independent `.venv`.

```powershell
.\.venv\Scripts\python.exe -m pytest -q
openspec validate railway-deployment --strict
.\.venv\Scripts\python.exe -m tools.prepare_railway_upload --output output/railway-upload-next
```

Build/upload the **prepared context directory**, not the raw repository root.
The curated seed lives in that context. Local-source deploy command used:

```powershell
& 'C:\Users\Admin（无密码）\.codex\tools\railway\5.70.0\railway.exe' up output/railway-upload --path-as-root --no-gitignore --service deepinsight-mini-web --project 7d5ba219-cc57-440f-a974-e884ab4c7179 --environment production --detach --json
```

For normal local development:

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8766
```

The real acceptance scripts are `tools/railway_acceptance.py`,
`tools/railway_browser_acceptance.py`, `tools/railway_scheduler_acceptance.py`, and
`tools/railway_persistence_acceptance.py`. They create real provider usage and/or
restart the service; do not rerun them as passive health probes. Existing receipts
are sufficient while the relevant implementation remains unchanged.

## Authorized demo budget update

On 19 October 2026, the user authorized increasing the live demo budget to 150 model calls and 400000 reserved/actual tokens per UTC day after acceptance exhausted the initial allowance. The usage ledger and budget gate were retained. Configuration deployment `1ad5a958-4e58-4e25-a2b5-1fa243c26b1b` succeeded, both environment values were read back from the running container, and the application source hashes still match the frozen release manifest. This configuration rollout supersedes the source deployment ID above without changing the application code.
