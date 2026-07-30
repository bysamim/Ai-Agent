# Persistence and Migration Foundation

## Purpose

This document defines the SQLAlchemy, psycopg, and Alembic foundation used by
AI-OS modules to access PostgreSQL. It establishes connection configuration,
engine/session ownership, transaction boundaries, deterministic schema naming,
migration execution, readiness reporting, and real-database integration tests.
It does not introduce product tables or repositories.

## Architecture

Persistence is an infrastructure adapter in a dedicated `aios-database`
workspace package. Domain and application modules may define repository and
unit-of-work ports later; they must not import SQLAlchemy. The API composition
root may inject the database readiness adapter through its existing
`ReadinessCheck` protocol.

```text
API / worker composition root
        │
        ├── DatabaseSettings ── secret file
        ├── AsyncEngine ─────── bounded SQLAlchemy pool
        ├── SessionFactory ──── AsyncSession per operation
        └── DatabaseReadinessCheck
                              │
                              ▼
                     PostgreSQL 17 / pgvector

Alembic CLI ── synchronous psycopg engine ── aios_migrator ── SET ROLE aios_owner
```

Runtime access uses SQLAlchemy's asyncio extension with psycopg 3. Migrations
use the same psycopg dialect synchronously because Alembic migration execution
is a bounded deployment operation. URLs are constructed with SQLAlchemy `URL`
objects so passwords are not manually escaped or interpolated into strings.

Engine creation is side-effect free with respect to the network: SQLAlchemy
opens connections lazily. Pool size, overflow, acquisition timeout, recycle,
statement timeout, and connection timeout are bounded for the M1/16 GB host.
`pool_pre_ping` detects stale pooled connections.

Each `session_scope` creates one session and one transaction. Success commits;
any exception rolls back; the context manager always closes the session.
Sessions must never be shared across concurrent tasks.

The readiness probe emits the shared `database.readiness.completed` event with
an outcome and duration only. It never logs the connection URL, SQL parameters,
credentials, or raw driver exception.

### Schema ownership

Alembic connects as `aios_migrator`, begins a transaction, assumes
`aios_owner`, and applies migrations. The non-login owner therefore owns schema
objects without giving the application login DDL privileges. The application
role receives only privileges explicitly granted by migrations or configured
owner default privileges.

The SQLAlchemy metadata naming convention produces stable names for indexes,
unique constraints, checks, foreign keys, and primary keys. Every revision
provides an upgrade and a feasible downgrade.

### Secret handling

Local settings point to an ignored password file; they do not accept a database
password value from committed configuration. The file must be regular,
non-empty, and owner-only (`0600`). Safe diagnostic summaries include the host,
port, database, username, and pool limits, but never the password or rendered
URL. Migration tooling uses the migrator secret; application runtime uses the
application secret.

## Folder Structure

```text
infrastructure/database/
├── pyproject.toml
├── alembic.ini
├── migrations/
│   ├── env.py
│   ├── script.py.mako
│   └── versions/
│       ├── 0001_database_baseline.py
│       └── 0002_conversations.py
└── src/aios_database/
    ├── __init__.py
    ├── config.py
    ├── engine.py
    ├── metadata.py
    ├── readiness.py
    └── transaction.py
scripts/database/
└── migrate.sh
tests/
├── integration/database/
└── unit/database/
```

## Dependencies

- SQLAlchemy 2.0.51 for typed engines, metadata, sessions, and transactions
- psycopg 3.3.4 with its binary distribution for PostgreSQL sync/async access
- Alembic 1.18.5 for revisioned schema evolution
- pydantic-settings for typed environment configuration
- pytest for unit and opt-in real PostgreSQL integration tests

Exact resolved versions and hashes are committed in `uv.lock`. PostgreSQL and
pgvector remain pinned by the Compose image digest.

## Implementation Plan

1. Add the isolated database workspace package and locked dependencies.
2. Implement immutable, secret-file-backed database settings.
3. Add shared naming-convention metadata and bounded engine factories.
4. Add async session/transaction context management.
5. Add an exception-safe, time-bounded readiness adapter.
6. Configure Alembic and create a reversible baseline revision.
7. Add migration and integration-test lifecycle scripts.
8. Validate upgrade, downgrade, clean upgrade, permissions, and readiness
   against the real local PostgreSQL service.

## Step-by-Step Tasks

1. Configure local credentials with `./scripts/database/configure.sh`.
2. Start PostgreSQL with `./scripts/database/start.sh`.
3. Apply migrations with `./scripts/database/migrate.sh upgrade head`.
4. Run unit and real integration tests with
   `./scripts/database/check-persistence.sh`.
5. Exercise downgrade and re-upgrade without deleting the durable volume.
6. Stop PostgreSQL and Colima when validation is complete.

## Acceptance Criteria

- Database infrastructure is a dedicated workspace package.
- Importing the package does not connect to PostgreSQL.
- Settings validate loopback defaults and owner-only secret files.
- Passwords and rendered credential URLs never appear in diagnostics.
- Async engine and session factories are typed and resource-bounded.
- Transactions commit on success, roll back on failure, and always close.
- Readiness is bounded, safe, and compatible with the API health protocol.
- Constraint names are deterministic.
- Alembic connects as migrator and creates objects as the non-login owner.
- The baseline migration upgrades and downgrades cleanly.
- Real PostgreSQL tests verify connectivity, transactions, rollback, ownership,
  migration state, pgvector, and readiness.
- Unit tests remain independent of Docker and the network.

## Testing Strategy

Unit tests use fakes and SQLAlchemy's lazy construction behavior to validate
settings, URL redaction, pool configuration, transaction semantics, metadata,
and readiness failure containment. They do not substitute SQLite for
PostgreSQL behavior.

Integration tests are marked `database` and require an explicit
`AIOS_RUN_DATABASE_TESTS=1` opt-in. The check script starts the approved local
service, migrates it, runs the marked tests, and preserves the volume. Tests
verify actual PostgreSQL 17 behavior and clean up only objects they own.

The full Python gate continues enforcing Ruff, strict mypy, 95% minimum branch
coverage, and all non-database tests. Compose and shell configuration tests
remain part of the database gate.

## Future Improvements

- Module-owned repository and unit-of-work ports
- Per-module schemas and row-level security
- Connection telemetry without credential leakage
- Statement classification and slow-query diagnostics
- Encrypted backup and restore automation
- Migration drift detection in CI
- pgvector index migrations after representative benchmarks
- Cloud profile with TLS and managed identity

## References

- [SQLAlchemy engine configuration](https://docs.sqlalchemy.org/en/20/core/engines.html)
- [SQLAlchemy psycopg dialect](https://docs.sqlalchemy.org/en/20/dialects/postgresql.html#psycopg)
- [SQLAlchemy asyncio](https://docs.sqlalchemy.org/en/20/orm/extensions/asyncio.html)
- [SQLAlchemy connection pooling](https://docs.sqlalchemy.org/en/20/core/pooling.html)
- [Alembic tutorial](https://alembic.sqlalchemy.org/en/latest/tutorial.html)
- [Alembic naming constraints](https://alembic.sqlalchemy.org/en/latest/naming.html)
- [psycopg asynchronous operations](https://www.psycopg.org/psycopg3/docs/advanced/async.html)
- [PostgreSQL foundation](POSTGRESQL_FOUNDATION.md)
- [Database technology decision](../decisions/0002-postgresql-pgvector.md)
