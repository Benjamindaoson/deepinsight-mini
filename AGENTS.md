# Submitted demo stability contract

The reviewer URLs and credentials were frozen on 2026-10-19. Treat this contract
as a project requirement during all future UI, backend and deployment changes.

- Mini: https://deepinsight-mini-web-production.up.railway.app/
- Lite: https://lite-frontend-production.up.railway.app/
- Keep the submitted Mini access code and Lite reviewer credentials unchanged.
  Do not print or commit them. Existing credentials are locally encrypted under
  ignored `data/private/railway/`; the tracked identity lock stores fingerprints.
- Develop and verify locally first. Ordinary feature-development instructions do
  not authorize a production release. Keep the submitted production demo running.
- Do not create replacement services, regenerate domains, unlink/delete volumes,
  rotate `MINI_ADMIN_TOKEN` or `MINI_VAULT_KEY`, delete `/persist/data/.session-secret`,
  or replace the existing database/provider vault to publish a feature.
- Before and after an explicitly requested Mini release, run
  `.venv\Scripts\python.exe -m tools.demo_stability` from this root. Stop release
  work if it fails; investigate and restore the original identity. Never update
  `deployment/demo-lock.json` merely to make a failed check pass.
- Release only into the project/environment/service pinned in that lock. Preserve
  the `/persist` volume and the last healthy source artifact. Validate the
  candidate locally, back up persistent state before migrations and restore the
  last healthy source on the SAME service if a release fails.
- This repository does not administer Lite. Checking Lite access is read-only;
  modifying or deploying Lite needs its own scoped instruction and safeguards.
- Do not promise zero downtime: the existing single volume-backed service may
  briefly restart during a release. A stable URL is not a platform uptime SLA.

Read `docs/deployment/stable-demo-access.md` for verification scope and recovery.
