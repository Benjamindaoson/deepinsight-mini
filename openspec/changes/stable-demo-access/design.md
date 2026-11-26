## Context

Both public URLs and access credentials have been submitted to reviewers. Mini uses one volume-backed Railway service. Lite remains independently managed.

## Goals / Non-Goals

Preserve entry points and detect accidental identity or credential drift. Do not redeploy, remove authentication, rotate secrets or change Lite infrastructure as part of this change.

## Decisions

Use a checked-in identity baseline and SHA-256 fingerprints of existing random Mini credentials. Keep actual credentials in ignored DPAPI-encrypted files. A read-only command checks Railway identity and both real sign-in flows. Require the check before and after future explicit releases; never update the baseline automatically on failure.

## Risks / Trade-offs

Single volume-backed releases can briefly interrupt service. Develop and test locally while production stays unchanged. These checks detect drift; they do not intercept arbitrary Railway console operations or guarantee platform uptime. External Lite availability is checked, not administered here.

## Migration Plan

Add local release tooling only. No production migration or restart. Restore the last healthy source artifact on the existing service if a future release fails; preserve the volume and credentials.
