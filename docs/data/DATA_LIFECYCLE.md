# Data Classification, Lifecycle, Backup, and Recovery

## Purpose

This policy defines how AI-OS classifies, collects, stores, derives, retains,
exports, deletes, backs up, and restores data. Local storage preserves privacy
only when ownership and lifecycle behavior are explicit.

## Architecture

### Data classes

| Class | Examples | Default handling |
|---|---|---|
| Public | Open documentation, public metadata | Normal integrity controls |
| Internal | Configuration, prompts, workflow definitions | Repository or application access only |
| Confidential | Conversations, projects, source code, documents, memories | Encrypted device, scoped access, excluded from logs |
| Restricted | Credentials, cookies, identity/financial/health data | Minimum collection, strongest scope, never prompt/log by default |

Classification inherits: a derived summary, embedding, thumbnail, transcript,
or backup is at least as sensitive as its source unless a reviewed
declassification process proves otherwise.

### Data ownership

Each durable record declares:

- owning module;
- user and optional project scope;
- source/provenance and creation mechanism;
- classification;
- lifecycle state and applicable retention policy;
- links to derived records and artifacts;
- export and deletion behavior.

Modules may reference stable IDs but cannot mutate another module's owned
records directly.

### Lifecycle states

```text
received
  → validated
  → active
  → archived or superseded
  → pending deletion
  → deleted

received/validated
  → quarantined or rejected
```

Derived data is reproducible where possible and tracks extractor, prompt,
model, chunker, and embedding versions. Quarantined content is unavailable to
agents and ordinary retrieval.

### Collection and minimization

- Collect only data required for an approved capability.
- Preserve source data only when the product needs reprocessing, provenance, or
  user access.
- Do not make durable memory from model output without the memory policy.
- Do not store full prompts, retrieved context, or tool payloads in operational
  telemetry by default.
- Allow the user to choose project and knowledge scopes before retrieval.
- External providers receive the minimum required data and only after policy
  and authorization checks.

### Provisional retention schedule

Final defaults become typed configuration and UI controls:

| Data | Provisional default |
|---|---|
| User-created projects/tasks/documents | Until user deletes |
| Conversation history | Until user deletes or configures expiry |
| Confirmed long-term memory | Until expiry, correction, or user deletion |
| Unconfirmed memory candidates | 30 days |
| Workflow execution detail | 90 days; longer summary/audit when required |
| Application logs | 14 days with size cap |
| Debug traces containing safe metadata | 7 days |
| Temporary extraction/browser files | End of successful run; cleanup after 24 hours on failure |
| Quarantined uploads | 7 days unless reviewed |
| Backups | Daily 7, weekly 4, monthly 3 after production data exists |

Retention never silently deletes the only copy of a user source or backup.
Audit retention and payload minimization are balanced: retain the fact and
decision metadata without retaining unnecessary confidential content.

### Export

Users can export by scope:

- projects, tasks, settings, conversations, and memories in documented JSON;
- documents and generated artifacts in their original or portable forms;
- citations and provenance metadata;
- automation definitions and audit summaries;
- a manifest containing schema, application, prompt/model, and export versions.

Exports are checksummed, created in a private staging location, expire after a
configured period, and exclude credentials, browser cookies, internal signing
keys, and unrelated scopes.

### Deletion

Deletion is an application use case, not raw table removal:

1. resolve the exact user/project/source scope;
2. preview affected primary, derived, indexed, cached, artifact, and backup data;
3. require confirmation proportionate to impact;
4. mark a recoverable pending-deletion state when appropriate;
5. remove or tombstone transactional data consistently;
6. delete chunks, embeddings, derived artifacts, caches, and queued work;
7. record a minimal non-sensitive audit fact;
8. verify the data is no longer retrievable.

Backup expiry completes deletion from rotating backups. Immediate cryptographic
erasure is a future option when per-scope encryption keys exist. Deletion must
not leave orphaned embeddings or allow a stale job to recreate the data.

### Backup architecture

A valid backup includes:

- PostgreSQL logical or physical backup with compatibility metadata;
- artifact/source storage snapshot;
- safe non-secret configuration and schema version;
- manifest, checksums, timestamp, application version, and encryption metadata.

Credentials, active cookies, model binaries, build outputs, caches, and
re-downloadable dependencies are excluded unless a specific recovery design
requires them.

Follow the 3-2-1 principle for production-important data: three copies, two
media or failure domains, one copy separated from the laptop. Backups containing
confidential data must be encrypted, access-controlled, and never committed to
Git. A synchronized folder alone is not proof of a recoverable backup.

### Recovery objectives

Initial targets, subject to restoration testing:

- **RPO:** at most 24 hours of durable user data loss
- **RTO:** restore core database and artifacts within 4 hours

Before production designation, restore into an isolated environment, verify
checksums and migrations, run integrity and retrieval checks, sample artifacts,
and document measured RPO/RTO. A backup that has not passed restore testing is
not accepted as recoverable.

### Corruption and incident recovery

- Stop writers and preserve evidence before repair.
- Never test restoration over the only live copy.
- Restore database and artifact generations from the same manifest.
- Run schema migration only after compatibility validation.
- Rebuild reproducible embeddings/indexes rather than trusting corrupted
  derivatives.
- Record missing, quarantined, or irrecoverable items without exposing their
  content.

## Folder structure

```text
packages/core/data_policy/     # Classification and lifecycle policies
packages/memory/               # Owned memory lifecycle
packages/knowledge/            # Source and derived knowledge lifecycle
infrastructure/storage/        # Artifact, export, and backup adapters
scripts/backup/                # Safe repeatable backup/restore entry points
docs/operations/recovery/      # Restore test reports
tests/data_lifecycle/          # Retention, export, deletion, recovery tests
```

Live data, exports, and backups live only under explicitly configured,
Git-ignored roots.

## Dependencies

Implementation depends on PostgreSQL backup tooling, checksums, encrypted
storage available on the target machine, schema migrations, artifact storage,
and typed lifecycle policies. Exact backup tooling is chosen in a dedicated ADR
after PostgreSQL bootstrap.

## Implementation plan

1. Add classification and ownership fields to relevant domain designs.
2. Implement artifact manifests and checksums.
3. Add retention and cleanup as idempotent durable jobs.
4. Implement scoped export and deletion with previews.
5. Implement encrypted backup and isolated restore commands.
6. Run and record disaster-recovery exercises before production designation.

## Step-by-step tasks

Each new durable data type must:

1. declare owner, scope, source, classification, and lifecycle states;
2. define retention, cleanup, export, and deletion;
3. define transaction and failure recovery;
4. define backup and schema compatibility;
5. add authorization and cross-scope isolation tests;
6. update storage growth estimates and operational documentation.

## Acceptance criteria

- Every durable data type has explicit ownership and lifecycle behavior.
- Derived data cannot outlive deletion policy for its source.
- Exports are portable, scoped, versioned, checksummed, and credential-free.
- Deletion removes retrieval paths and prevents stale-job recreation.
- Backups are encrypted, separated from live storage, and covered by retention.
- A documented isolated restore meets measured RPO/RTO before production.

## Testing strategy

- Unit-test lifecycle transitions and retention calculations.
- Integration-test transactional deletion and derived-record cleanup.
- Test cross-project exports and deletions fail closed.
- Test interrupted cleanup, duplicate jobs, stale workers, and low disk.
- Restore real test fixtures into an empty isolated environment and verify
  schema, counts, checksums, citations, and representative retrieval.
- Scan exports and diagnostics for excluded credentials and scopes.

## Future improvements

- Per-project encryption keys and cryptographic erasure
- Incremental and deduplicated encrypted backups
- User-configurable legal hold and retention profiles
- Multi-device export/import and conflict handling

## References

- [Product requirements](../product/PRODUCT_REQUIREMENTS.md)
- [Threat model](../security/THREAT_MODEL.md)
- [Configuration and secrets](../standards/CONFIGURATION_AND_SECRETS.md)
- [Resource budget](../operations/RESOURCE_BUDGET.md)
