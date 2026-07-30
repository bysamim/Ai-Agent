# Milestone 1 Plan: Repository and Core Platform

**Status:** Complete and accepted on 2026-07-30. See the
[Milestone 1 exit review](MILESTONE_1_EXIT_REVIEW.md).

## Purpose

This plan converts the accepted architecture into session-sized implementation
tasks. Milestone 1 ends with a reproducible dashboard/API/worker foundation,
PostgreSQL/pgvector, migrations, observability, and local quality gates. It does
not implement AI chat, memory, RAG, agents, or automation.

## Architecture

Milestone 1 creates three deployables—dashboard, API, and worker—plus
project-scoped PostgreSQL infrastructure. Each task leaves the repository
working and commits one coherent outcome.

## Folder structure

The milestone incrementally creates root workspace manifests, `apps/api`,
`apps/dashboard`, `apps/worker`, the minimum `packages/core` required for health
contracts, `infrastructure/database`, `deployment`, `scripts`, and tests.

## Dependencies

Milestone 0 policies and ADRs are required. Host-changing installations require
explicit approval. Framework and tool versions are resolved into lockfiles
during their owning tasks.

## Implementation plan

### Sprint 1 — Host and workspace prerequisites

#### M1-S1-T1: Git identity and prerequisite doctor

- Configure repository-local Git name/email chosen by the owner.
- Add version pin files and a non-mutating prerequisite diagnostic.
- Document missing tools and safe installation boundaries.
- Tests: shell/static diagnostics with missing-tool cases.
- Commit: `chore: define local development prerequisites`

#### M1-S1-T2: Install uv and bootstrap Python workspace

- Install uv with explicit host approval.
- Provision CPython 3.13 without modifying system Python.
- Create `pyproject.toml`, package roots, development groups, and `uv.lock`.
- Configure Ruff, mypy strict baseline, and pytest.
- Tests: frozen sync, format, lint, type, empty/smoke unit suite.
- Commit: `build: bootstrap locked Python workspace`

### Sprint 2 — Backend foundation

#### M1-S2-T1: FastAPI health vertical slice

- Create API composition root, typed settings, structured error envelope,
  correlation ID, liveness/readiness endpoints, and tests.
- Add safe `.env.example`.
- Tests: settings, health, errors, correlation IDs, OpenAPI generation.
- Commit: `feat(api): establish typed service foundation`

#### M1-S2-T2: Worker process foundation

- Create worker composition root, shutdown/cancellation lifecycle, readiness,
  structured logging context, and deterministic smoke tests.
- No durable queue or LangGraph yet.
- Commit: `feat(worker): establish background process foundation`

### Sprint 3 — Frontend foundation

#### M1-S3-T1: Node/pnpm and Next.js workspace

- Install/pin Node 24 LTS and pnpm 10 with host approval.
- Create Next.js App Router, strict TypeScript, Tailwind, ESLint, Prettier,
  Vitest, Testing Library, lockfile, and accessible shell.
- Commit: `build(dashboard): bootstrap locked Next.js workspace`

#### M1-S3-T2: Dashboard health and design foundation

- Add shadcn/ui foundation, design tokens, application shell, API health client,
  loading/error states, and accessibility tests.
- No full dashboard modules yet.
- Commit: `feat(dashboard): add accessible application shell`

### Sprint 4 — Database foundation

#### M1-S4-T1: Container runtime and PostgreSQL/pgvector

- Install approved Docker-compatible runtime with host approval.
- Add pinned Compose service, internal network, volume, health check, roles, and
  safe local configuration.
- Commit: `build(database): add local PostgreSQL pgvector service`

#### M1-S4-T2: SQLAlchemy and Alembic foundation

- Add engine/session/transaction adapters, naming conventions, base migration,
  readiness check, and real PostgreSQL integration tests.
- Commit: `feat(database): establish persistence and migrations`

### Sprint 5 — Operations and exit

#### M1-S5-T1: Structured observability

- Define log schema, redaction, health diagnostics, safe build metadata, and
  resource telemetry interfaces across API and worker.
- Commit: `feat(observability): standardize service diagnostics`

#### M1-S5-T2: Root commands and CI-equivalent validation

- Add Makefile/scripts for bootstrap, check, tests, builds, services, and doctor.
- Add GitHub Actions only after local commands pass.
- Add secret, docs-link, lockfile, and architecture checks.
- Commit: `ci: establish reproducible quality gates`

#### M1-S5-T3: Milestone 1 acceptance and recovery exercise

- Re-run a clean bootstrap, service startup, migration, health, shutdown,
  volume-preserving restart, and quality suite.
- Record target-machine idle baseline.
- Update roadmap and propose Milestone 2.
- Commit: `docs: record core platform acceptance`

## Step-by-step tasks

For each listed task, the active `Task.md` entry will specify exact files,
commands, test evidence, acceptance criteria, risks, commit, and one next task.
Tasks are not silently combined when they require separate host approval or
large dependency downloads.

## Acceptance criteria

- Python and frontend workspaces install reproducibly from locks.
- API, worker, dashboard, and database have tested health behavior.
- PostgreSQL migrations work from empty state and survive restart.
- Services bind only to approved local interfaces.
- `make check` passes from repository root.
- No AI model, RAG, browser, voice, or agent dependency is installed.
- Idle resource baseline is recorded on the target Mac.

## Testing strategy

Use unit tests for settings and lifecycle, API contract tests, real PostgreSQL
integration tests, dashboard component/accessibility tests, process smoke tests,
frozen dependency installation, build validation, and one core end-to-end health
path.

## Future improvements

Milestone 2 adds the provider-neutral model gateway and streaming conversation.
CI matrices, release packaging, and full disaster recovery mature in later
milestones.

## References

- [Bootstrap specification](../bootstrap/BOOTSTRAP_SPECIFICATION.md)
- [Master roadmap](MASTER_ROADMAP.md)
- [Milestone 0 exit review](MILESTONE_0_EXIT_REVIEW.md)
