# ADR-0002: Use PostgreSQL and pgvector as the Durable Store

- **Status:** Accepted
- **Date:** 2026-07-29
- **Owners:** AI-OS owner
- **Decision scope:** Persistence and semantic search
- **Supersedes:** Not applicable

## Purpose

Select a durable database that supports transactional application state,
workflow coordination, metadata filtering, and vector retrieval locally.

## Architecture

PostgreSQL owns relational data and durable job/event state. pgvector stores
embeddings with source and scope metadata. Artifact binaries remain behind a
storage port and are referenced by opaque keys.

## Decision

Use PostgreSQL with pgvector for all production durable metadata and semantic
indexes. SQLite is limited to isolated tests or explicitly disposable tooling.

## Consequences

- One service supplies transactions, migrations, indexing, and vectors
- Production behavior must be tested against real PostgreSQL
- Schema ownership and migrations require discipline
- A managed PostgreSQL provider can later replace the local adapter

## Folder structure

Database adapters and migrations live under `infrastructure/database`; module
repositories implement ports owned by application packages.

## Dependencies

PostgreSQL, pgvector, SQLAlchemy, Alembic, and a project-scoped Docker Compose
profile.

## Implementation plan

Pin an image, add health/readiness, create roles and migrations, then validate
transactions, vector operations, backup, and restore.

## Step-by-step tasks

1. Add Compose and safe configuration.
2. Add SQLAlchemy session/transaction ports.
3. Create the initial migration.
4. Test pgvector and recovery.

## Acceptance criteria

- Migrations work on an empty and existing test database.
- Module data ownership is enforced.
- Vector records retain scope and provenance.
- Backup and isolated restore are demonstrated before production.

## Testing strategy

Run migration, transaction, concurrency, pgvector, deletion, backup, and restore
integration suites against real PostgreSQL.

## Future improvements

Evaluate specialized vector or queue infrastructure only after measured
PostgreSQL limitations.

## References

- [Data lifecycle](../data/DATA_LIFECYCLE.md)
- [Module boundaries](../architecture/MODULE_BOUNDARIES.md)
