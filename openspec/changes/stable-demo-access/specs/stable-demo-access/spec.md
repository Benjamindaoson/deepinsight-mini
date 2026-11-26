## ADDED Requirements

### Requirement: Stable reviewer entry points

Future releases MUST preserve the submitted public demo URLs and existing credentials. Mini checks SHALL reject changed project, environment, service, domain, volume, mount path, host or credential fingerprints.

#### Scenario: Infrastructure or credential drift
- **WHEN** the observed configuration differs from the frozen baseline
- **THEN** the check exits unsuccessfully without changing the baseline or exposing secret values

### Requirement: Actual sign-in verification

The release check SHALL verify Mini with its original access code and Lite with its original Basic authentication credentials, without invoking billable inference.

#### Scenario: Existing access works
- **WHEN** both unchanged credentials authenticate at the submitted URLs
- **THEN** a redacted successful receipt records the checked URLs and HTTP results

### Requirement: Local development preserves the deployed demo

Development MUST run locally until an explicit release instruction. A future release MUST run access checks before and after updating the existing Mini service. No service, domain, volume or secret recreation is authorized by ordinary feature development.

#### Scenario: Local feature development
- **WHEN** a developer changes application code
- **THEN** the deployed demo remains unchanged until an explicitly requested release
