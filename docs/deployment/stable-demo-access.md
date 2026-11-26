# Stable assessment demo access

The final submission links remain:

| Demo | Submitted URL | Authentication |
| --- | --- | --- |
| Mini | https://deepinsight-mini-web-production.up.railway.app/ | Original access code retained |
| Lite | https://lite-frontend-production.up.railway.app/ | Original reviewer Basic credentials retained |

Credentials are intentionally absent from this document. Do not remove access
controls or rotate credentials as part of ordinary UI/function work. Application
model quotas and evidence gates remain in effect.

## Local-first release procedure

1. Develop and test the candidate locally; leave the deployed demo unchanged.
2. Obtain an explicit instruction to release. Run
   `.venv\Scripts\python.exe -m tools.demo_stability` from the repository root.
3. Preserve a known-good source artifact and a consistent backup of persistent
   data before database migrations. Use only the existing linked production
   project, environment and service recorded in `deployment/demo-lock.json`.
4. Update that existing service without recreating its domain, volume, credentials
   or encrypted provider configuration. Do not deploy the developer database or
   reset the usage ledger.
5. Run the same stability command after the deployment. On failure, investigate
   immediately and restore the last healthy source artifact to the same service.
   Never rewrite the lock to accept accidental changes. Restore data only with
   migration-specific review; avoid overwriting data created after the backup.

The check is read-only: Railway status/variables, original Mini sign-in, health,
Ask AI, Overview, Monitor and Reports, and original Lite sign-in. It does not
invoke LLM inference, trigger monitoring, send messages, change Railway settings,
or create a deployment. It writes a redacted result to
`output/evidence/railway/stability-check.json` and exits nonzero on failure.

Run it on the authorized Windows operator account with the logged-in Railway CLI
and the original DPAPI-encrypted `operator.sealed` and `lite-access.sealed` files
under `data/private/railway/`. Missing CLI auth or credentials is a failed check,
not permission to generate replacements. Preserve these files in an appropriate
private backup; DPAPI ciphertext is tied to the Windows account.

## Scope and limits

The frozen lock detects project, environment, service, generated domain identity,
host, volume, mount path and random Mini admin/master-key fingerprint drift. It
also checks the submitted Lite username/password against their local fingerprint
and actual deployed login. Lite infrastructure is independently managed; no
changes are made to the Lite repository or deployment here.

This is a required release procedure and read-only detector, not an interception
of arbitrary Railway console operations. It does not assert AI provider quota,
current evidence completeness or all Lite features. Those have separate checks.

Stable URLs and credentials survive ordinary deployments to the existing service.
The present single service with an attached persistent volume can briefly stop
while Railway hands the volume to a new deployment. It is not a zero-downtime
architecture. Keep production frozen during review while local development
continues; any stronger availability requirement needs a separate architecture
and budget decision. Platform/account/resource availability also remains a
dependency.
