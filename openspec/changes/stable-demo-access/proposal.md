## Why

The assessment has already been submitted with permanent demo links and credentials. Future development must preserve those entry points and keep the currently deployed demo available during local work.

## What Changes

- Pin the existing Mini Railway project, production service, domain and persistent volume.
- Add a read-only check of deployment identity, credential fingerprints and actual sign-in.
- Record a local-first release policy and the unchanged Lite access requirement.

## Capabilities

### New Capabilities

- `stable-demo-access`: Verify existing demo addresses and credentials before and after an explicitly authorized release.

### Modified Capabilities

None.

## Impact

Release tooling, deployment documentation and project instructions only. No application authentication change, production restart or Lite repository change.
