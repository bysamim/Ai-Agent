# Configuration and Secret Handling

## Purpose

This policy defines how AI-OS configuration is modeled, loaded, validated,
documented, logged, and changed without exposing credentials or coupling domain
logic to a machine-specific environment.

## Configuration model

Configuration has four classes:

| Class | Examples | Source control |
|---|---|---|
| Public defaults | ports, timeouts, feature defaults | Yes |
| Environment profile | local/test/production behavior | Yes, without secrets |
| Machine-local values | storage roots, resource limits | Example only |
| Secrets | tokens, passwords, signing keys | Never |

Precedence, from lowest to highest:

1. typed application defaults;
2. committed non-secret profile;
3. environment variables or an ignored local `.env`;
4. explicit process arguments for operational overrides where supported.

Secret values must never be accepted through command-line arguments because they
can appear in process listings and shell history.

## Naming

Environment variables use the `AIOS_` prefix and uppercase nested names:

```text
AIOS_ENVIRONMENT=local
AIOS_API_PORT=8000
AIOS_DATABASE_HOST=localhost
AIOS_MODEL_DEFAULT_PROFILE=balanced
```

Secret variables name the credential purpose without embedding its value:

```text
AIOS_DATABASE_PASSWORD=<secret>
AIOS_GITHUB_TOKEN=<secret>
```

Model identifiers, resource budgets, and feature switches are configuration,
not secrets. Personal paths and repository URLs may still be sensitive and
should use ignored machine-local configuration.

## Typed settings

Each deployable process owns a typed settings object assembled at its
composition root. Settings validation must:

- reject missing required values;
- reject unknown or malformed security-sensitive values;
- validate ranges, URLs, paths, and enum-like choices;
- report the field and safe remediation without printing its value;
- complete before accepting work.

Domain and application services receive the specific policy values they need,
not the entire settings object.

## Files

- `.env.example` contains documented, non-secret placeholders when runtime
  configuration begins.
- `.env` and `.env.*` remain ignored, except explicitly allowed examples.
- Committed profiles live under `config/` and contain no credentials.
- Test secrets are synthetic and scoped to ephemeral test infrastructure.
- Production-like secret files are never baked into container images.

The project does not yet have runtime settings; an `.env.example` should be
created with the first service bootstrap, when its actual variables are known.

## Secret storage

For local development, secrets may be injected from:

- macOS Keychain through a documented adapter or launcher;
- an ignored `.env` file with restrictive local permissions;
- process environment supplied by an approved secrets tool.

For future cloud deployment, a secret-manager adapter supplies the same
settings contract. Application modules must not depend directly on a specific
secret manager.

## Logging and diagnostics

- Secret fields are represented with redacted types where supported.
- Logs never contain environment dumps, authorization headers, cookies, or full
  connection strings.
- Diagnostic exports use an allowlist of safe fields.
- Errors report secret names, not values.
- URLs are sanitized when credentials or sensitive query strings may exist.
- Prompt and document telemetry is disabled by default or records safe metadata
  only.

Redaction is defense in depth; the primary rule is not to pass secrets into
logging calls.

## Rotation and lifecycle

Every secret must have an owner, purpose, scope, and revocation path. When a
secret changes:

1. provision the replacement with least privilege;
2. update the local injection source;
3. restart or reload only the affected service;
4. verify operation without logging the value;
5. revoke the old credential;
6. record the rotation event without secret material.

Suspected exposure triggers immediate revocation. Removing a secret from Git
does not make it safe again.

## Configuration changes

A configuration addition must include:

- typed declaration and validation;
- safe default or a clear required status;
- `.env.example` or profile documentation;
- tests for valid, missing, and malformed values;
- redaction classification;
- operational effect and restart behavior;
- migration or compatibility notes when a name or meaning changes.

Feature flags must have an owner, removal condition, and safe default. They
cannot bypass authorization or security policy.

## Acceptance criteria

- No secret values are committed, logged, or passed through command arguments.
- Every runtime setting has a type, validation rule, and documented source.
- Configuration failures happen before the service accepts work.
- Local and future cloud secret sources implement replaceable boundaries.
- Diagnostic output is allowlisted and safe to share.
- Secret rotation and exposure response are documented.

## Testing strategy

- Unit-test settings precedence and validation.
- Test redaction in logs, errors, and diagnostic exports.
- Scan commits and build artifacts for known secret patterns.
- Verify container images do not contain local `.env` files.
- Test rotation behavior for long-lived processes when implemented.
- Test configuration compatibility during upgrades.

## References

- [Engineering standards](ENGINEERING_STANDARDS.md)
- [Git workflow](GIT_WORKFLOW.md)
- [Definition of Done](DEFINITION_OF_DONE.md)
