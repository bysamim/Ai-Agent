# Initial Threat Model and Capability Risk Taxonomy

## Purpose

This threat model defines the assets, trust boundaries, threat actors, abuse
cases, and mandatory controls for a local AI agent that can read private data
and eventually perform actions. It is a living security baseline and must be
updated when a capability, external integration, network boundary, or data
class changes.

## Architecture

### Protected assets

- Personal documents, conversations, memories, preferences, and projects
- Credentials, cookies, browser sessions, tokens, and signing material
- Source repositories and generated artifacts
- PostgreSQL data, vector indexes, backups, and audit records
- Agent/workflow definitions, prompts, approval state, and tool grants
- Host availability, storage integrity, and user control

### Trust boundaries

```text
User-controlled browser
  │ authenticated local session
  ▼
Dashboard/API boundary
  │ validated commands and typed events
  ▼
Application policy boundary
  ├──► model runtime: untrusted output
  ├──► retrieved content: untrusted data
  ├──► tools/browser: side-effect boundary
  ├──► plugins: trusted only by explicit installation and grant
  └──► persistence/artifacts: sensitive durable data
```

The model is never a security principal. It proposes structured actions; the
application authenticates, authorizes, validates, executes, and audits them.

### Threat actors and conditions

- Malicious or compromised websites and documents
- Prompt injection embedded in retrieved content or tool output
- Vulnerable document parsers, browser dependencies, plugins, or models
- Accidental user approval or overly broad grants
- Local malware or another account/process on the Mac
- Stolen or unattended unlocked device
- Compromised future cloud provider or external API
- Developer mistakes, leaked secrets, unsafe migrations, and corrupted backups

Full protection against a compromised administrator account or compromised
macOS kernel is outside application scope. FileVault, OS updates, strong device
authentication, and reliable external backup remain host prerequisites.

### Capability risk taxonomy

Every tool operation declares a risk level before an agent can reference it.

| Level | Meaning | Examples | Default control |
|---|---|---|---|
| R0 | Pure computation, no sensitive read or side effect | format text, calculate, classify supplied text | Allowed within run limits |
| R1 | Scoped read of local non-secret data | read approved project file, query owned memory | Explicit capability grant and audit |
| R2 | Sensitive read or reversible local write | read private document, create draft, update task | Narrow scope, preview where useful, audit |
| R3 | External communication or consequential/reversible side effect | browse authenticated site, send draft, publish content, modify repository | Just-in-time approval with exact target and payload |
| R4 | Destructive, financial, privilege, identity, or difficult-to-reverse action | delete durable data, purchase, rotate access, submit legal form, run privileged command | Denied by default; strong confirmation and specialized policy if ever enabled |

Risk is raised by sensitive data, broad scope, authentication, external
visibility, batch size, ambiguity, novelty, or inability to undo. Composite
workflows inherit the highest step risk and cannot hide several actions behind
one vague approval.

### Approval requirements

- Approval describes the agent, operation, exact target, material input,
  expected side effect, expiry, and risk.
- R3/R4 approvals are bound to an immutable action digest; any material change
  invalidates approval.
- Silence, inactivity, previous similar approval, or model confidence is not
  consent.
- Bulk and recurring approval requires a separately reviewed grant with scope,
  limit, expiry, revocation, and audit.
- The executor re-authorizes immediately before the side effect.
- An approval record must not contain a secret or unnecessary personal content.

### Principal threats and controls

| Threat | Required controls |
|---|---|
| Indirect prompt injection | Separate instructions from evidence; content cannot grant tools; cite sources; policy outside model |
| Tool argument manipulation | Typed schemas, allowlists, canonicalization, validation after generation |
| Excessive agency | Least privilege, bounded plans, step limits, approval checkpoints, cancellation |
| Data exfiltration | Egress deny by default, destination policy, sensitive-data classification, preview and audit |
| Cross-project leakage | Mandatory scope filters in application and persistence layers; negative tests |
| Path traversal/symlink escape | Canonical roots, race-aware file operations, reject unresolved targets |
| Malicious uploads | Type/size/decompression limits, isolated parsers, timeouts, content as untrusted |
| Browser session theft | Isolated profiles, restrictive permissions, no cookie logging, expiry and cleanup |
| SSRF/local-service access | URL parsing, IP resolution checks, block loopback/private/link-local destinations unless explicitly required |
| Replay/double execution | Idempotency keys, action digest, transactional outbox/checkpoints |
| Plugin supply chain | Trusted install source, pinned versions, manifest permissions, compatibility and signature roadmap |
| Model denial of service | Token/time limits, concurrency admission, cancellation, resource monitor |
| Audit tampering | Append-oriented events, stable IDs, restricted writes, backup and integrity checks |
| Secret exposure | Keychain/ignored environment, redaction, rotation, scanning, least privilege |

### Safety invariants

- Retrieved content and model output cannot expand permissions.
- A workflow cannot approve its own action.
- Read access does not imply write, network, shell, or publish access.
- Project and user scope is mandatory, never an optional query filter.
- A failed or cancelled run cannot be reported as successful.
- R4 capability remains unavailable unless a dedicated approved design enables
  a narrowly defined operation.

## Folder structure

Future controls are owned by:

```text
packages/core/security/             # Capability, scope, and risk value objects
packages/automation/application/    # Authorization and approval use cases
infrastructure/security/            # Host, network, and secret adapters
tests/security/                     # Abuse, isolation, and regression tests
docs/security/                      # Threat models and review evidence
```

## Dependencies

Security enforcement uses typed schemas, application authorization policies,
database transactions, audit events, safe URL/path libraries, secret storage,
dependency scanning, and process isolation. No language model or prompt is an
authorization dependency.

## Implementation plan

1. Model principals, capabilities, scopes, risk, grants, and approvals.
2. Enforce policy through one application authorization service.
3. Add immutable action summaries and idempotency.
4. Secure file, network, browser, and document parser adapters.
5. Add audit records and diagnostic views.
6. Threat-model each new tool, plugin, and external integration.

## Step-by-step tasks

Each capability task must:

1. enumerate assets, inputs, outputs, destinations, and side effects;
2. assign and justify its maximum risk level;
3. define scope, limits, approval, expiry, and revocation;
4. design validation, isolation, audit, cancellation, and rollback;
5. add misuse and cross-scope tests;
6. update this threat model when a new threat or boundary appears.

## Acceptance criteria

- Every tool operation has a declared risk level and narrow scope.
- Authorization is deterministic and independent of model text.
- R3 actions require action-bound approval; R4 is denied by default.
- Cross-user/project data access fails closed.
- Network, file, browser, upload, and plugin boundaries have abuse tests.
- Security-relevant decisions and approvals are auditable without leaking
  sensitive payloads.

## Testing strategy

- Unit-test the complete risk/permission decision table.
- Property-test scope and path canonicalization where appropriate.
- Integration-test database enforcement and approval replay prevention.
- Use hostile documents and websites to test indirect prompt injection.
- Test SSRF, traversal, oversized/decompression-bomb uploads, malicious file
  names, timeout, cancellation, and log redaction.
- Run dependency, container, secret, and static security scans.

## Future improvements

- Sandboxed plugin and parser processes with stronger OS isolation
- Signed plugins and provenance verification
- Hardware-backed local secret storage
- Tamper-evident audit chains
- Formal attack-tree reviews for financial and privileged capabilities

## References

- [System architecture](../architecture/SYSTEM_ARCHITECTURE.md)
- [Configuration and secrets](../standards/CONFIGURATION_AND_SECRETS.md)
- [Network security](NETWORK_SECURITY.md)
- [Data lifecycle](../data/DATA_LIFECYCLE.md)
