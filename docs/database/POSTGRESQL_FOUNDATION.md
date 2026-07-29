# PostgreSQL and pgvector Foundation

## Purpose

This document defines the first durable AI-OS datastore and its local container
runtime. The task provides a reproducible PostgreSQL/pgvector service, safe
credential bootstrap, least-privilege roles, lifecycle commands, and validation
without introducing application persistence code or migrations.

## Architecture

The selected runtime is Colima with Docker Engine compatibility. Colima runs a
small Linux virtual machine through Lima and exposes the standard Docker CLI and
Compose interfaces. The AI-OS profile is bounded to 2 CPUs, 2 GiB RAM, and a
30 GiB sparse virtual disk. Kubernetes and containerized model execution remain
disabled.

This is preferred over Docker Desktop for the target Mac because it avoids an
always-present graphical control plane and commercial Desktop licensing
boundary while preserving standard Docker/Compose compatibility. The exact
user-local toolchain is:

- Colima 0.10.3
- Lima 2.2.0
- Docker CLI 29.6.2
- Docker Compose 5.3.1

PostgreSQL runs from the multi-architecture
`pgvector/pgvector:0.8.2-pg17-bookworm` image pinned by immutable digest after
pull. PostgreSQL 17 is chosen as the established supported server line already
recorded in the architecture decisions. pgvector 0.8.2 is installed by the
image and enabled during first-cluster initialization.

```text
macOS application processes
        │
        │ 127.0.0.1:5432, SCRAM-SHA-256
        ▼
Colima port forward
        │
        ▼
PostgreSQL 17 + pgvector 0.8.2
        │
        ├── aios_admin      bootstrap/operations only
        ├── aios_migrator   schema change login, member of aios_owner
        ├── aios_owner      NOLOGIN object owner
        └── aios_app        bounded application login
```

The container joins a project-scoped internal network for future service
traffic and a dedicated bridge used only for host ingress. Its only published
socket binds explicitly to macOS loopback. The second network is necessary
because Docker suppresses published ports for containers attached exclusively
to an internal network. The database has a named volume; `docker compose down`
preserves it, while volume deletion is a separate, approval-bound destructive
operation.

## Folder Structure

```text
deployment/database/
├── compose.yaml                  # Pinned local database service
└── init/
    └── 00-initialize.sh          # First-cluster extension and roles
scripts/database/
├── configure.sh                  # Generate ignored local secrets
├── start.sh                      # Start and wait for health
├── status.sh                     # Read-only service status
├── stop.sh                       # Stop while preserving data
└── verify.sh                     # Live security/role/vector checks
tests/database/
└── configuration_test.sh         # Non-runtime manifest and script tests
storage/database/                 # Ignored local credentials/runtime metadata
```

Docker maintains the named volume and image layers inside the bounded Colima
virtual disk, not in a host bind mount.

## Dependencies

Host dependencies are native arm64 Colima, Lima, Docker CLI, and Docker Compose
binaries installed under user-owned locations. Runtime dependencies are the
pinned pgvector/PostgreSQL image and its upstream base layers.

Measured after initialization, the user-local host binaries consume about
161 MB. Colima's sparse VM state, the 646 MB image, and the approximately 48 MB
initialized database volume consume about 2.1 GB of host storage. These are
observations from the target Mac, not capacity guarantees.

The scripts use Bash, OpenSSL, Docker, and Docker Compose. No Python runtime
database driver, SQLAlchemy adapter, Alembic migration, or application schema is
added in this task.

## Implementation Plan

1. Download exact native host artifacts from official release channels.
2. Verify published SHA-256 checksums or release API digests before install.
3. Install binaries under `~/.local` and the Compose plugin under the
   user-owned Docker CLI directory.
4. Start one bounded Colima profile with Docker runtime and no Kubernetes.
5. Pull the versioned pgvector image and lock its platform-specific digest.
6. Add Compose, secret generation, role initialization, and lifecycle scripts.
7. Validate the rendered Compose model without exposing secret values.
8. Start a fresh database, wait for health, and verify security and vector SQL.
9. Prove stop/start persistence and leave the service stopped after validation.

## Step-by-Step Tasks

Configure local credentials once:

```text
./scripts/database/configure.sh
```

Start, inspect, verify, and stop:

```text
./scripts/database/start.sh
./scripts/database/status.sh
./scripts/database/verify.sh
./scripts/database/stop.sh
```

The configure script creates three independent random credentials with
owner-only file permissions under ignored `storage/database/secrets/`. It never
prints credential values. Start fails closed if any secret is missing or has
unsafe permissions.

The database is intentionally not started at login. Start Colima only when
database or container work is needed, then use `colima stop aios` after the
Compose service is stopped to release its VM memory.

## Acceptance Criteria

- Every host binary is native arm64, exact-versioned, and user-local.
- Colima uses the Docker runtime with 2 CPUs, 2 GiB RAM, 30 GiB sparse disk, and
  Kubernetes disabled.
- The image includes exact PostgreSQL and pgvector versions and is digest
  pinned.
- The host port binds only to `127.0.0.1`.
- Host TCP authentication uses SCRAM-SHA-256.
- Credentials are random, independent, ignored, owner-readable only, and never
  committed or printed.
- The application role is not superuser, cannot create databases or roles, and
  cannot create schema objects.
- The migrator can assume the non-login owner role but the application cannot.
- The `vector` extension exists and vector distance SQL succeeds.
- Health checks gate readiness and use bounded retries.
- CPU, memory, process count, and shared memory are bounded.
- Stop/start preserves a test record and ordinary stop preserves the volume.
- Full deletion remains an explicit, documented, approval-bound action.

## Testing Strategy

Static tests parse rendered Compose output and inspect scripts for pinned image,
loopback publication, separated internal and ingress networking, health checks,
resource limits, read-only secret mounts, and absence of literal passwords.

Live verification checks server/extension versions, `password_encryption`,
host-based authentication content, role attributes and membership, failed
application DDL, successful vector operations, container health, architecture,
resource configuration, and an actual loopback TCP connection. A persistence
smoke test writes a marker, restarts the service without removing its volume,
and confirms the marker survives.

Tests must redact credentials and use `ON_ERROR_STOP`. Failure diagnostics may
include container state and safe log tails but never environment dumps or
secret contents.

## Future Improvements

- SQLAlchemy 2 and psycopg 3 infrastructure adapter
- Alembic migrations owned by `aios_migrator`
- Schema-level row security and tenant/user ownership policies
- Encrypted logical backups with automated restore tests
- PostgreSQL readiness integration in FastAPI and the worker
- pgvector index selection and hardware benchmarks using representative data
- Connection pooling and bounded statement/transaction timeouts
- Image provenance verification and automated digest update review
- Remote TLS configuration if the database ever leaves loopback

## References

- [Colima project](https://github.com/abiosoft/colima)
- [Lima releases](https://github.com/lima-vm/lima/releases)
- [Docker CLI static releases](https://download.docker.com/mac/static/stable/aarch64/)
- [Docker Compose startup order](https://docs.docker.com/compose/how-tos/startup-order/)
- [pgvector Docker support](https://github.com/pgvector/pgvector#docker)
- [PostgreSQL pg_hba.conf](https://www.postgresql.org/docs/17/auth-pg-hba-conf.html)
- [PostgreSQL password authentication](https://www.postgresql.org/docs/17/auth-password.html)
- [Database technology decision](../decisions/0002-postgresql-pgvector.md)
- [Resource budget](../operations/RESOURCE_BUDGET.md)
- [Network security policy](../security/NETWORK_SECURITY.md)
