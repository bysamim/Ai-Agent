# Milestone 1 Exit Review

## Purpose

This review defines and records the exit evidence for Milestone 1, Repository
and Core Platform. It proves that the development workspace, API, worker,
dashboard, PostgreSQL foundation, migrations, observability, and quality gates
operate together on the target Mac.

This is a platform recovery exercise, not a production backup claim. Encrypted
backup, isolated restore, application-data integrity verification, and measured
RPO/RTO remain future production-hardening work.

## Architecture

The acceptance path exercises every Milestone 1 deployable and its operational
boundary:

```text
committed locks ──> Python/frontend environments ──> quality gate
                                                    │
                                                    ▼
dashboard ──HTTP──> API health              worker lifecycle
                       │
                       ▼
                PostgreSQL readiness
                       │
                       ▼
             migration + durable volume
```

The exercise has four phases:

1. **Reproducibility:** restore project dependencies from committed locks.
2. **Static acceptance:** run the complete stateless quality gate.
3. **Runtime recovery:** start, migrate, validate, stop, restart, and revalidate
   durable PostgreSQL while exercising API, worker, and dashboard processes.
4. **Resource observation:** sample the warm core-service idle state on the
   target hardware without extrapolating to future model workloads.

All services bind to loopback. Cleanup stops processes and containers while
preserving the named database volume.

## Folder Structure

```text
docs/
├── operations/
│   └── benchmarks/
│       └── MILESTONE_1_CORE_IDLE.md
└── roadmap/
    ├── MILESTONE_1_EXIT_REVIEW.md
    └── MILESTONE_2_PLAN.md
Task.md
```

The acceptance task adds evidence and planning documents only. Existing
version-controlled commands remain the executable source of truth.

## Dependencies

- Target: MacBook Air M1, 16 GB unified memory, 512 GB SSD
- Git and the committed repository
- uv 0.12.0 with CPython 3.13.14
- Node.js 24.18.1 and pnpm 10.34.5
- Colima 0.10.3, Docker 29.6.2, and Docker Compose 5.3.1
- Pinned PostgreSQL 17/pgvector 0.8.2 image
- Standard macOS process and virtual-memory diagnostics

No Ollama model, browser runtime, cloud service, or new application dependency
is required.

## Implementation Plan

1. Confirm a clean repository and stopped project services.
2. Restore locked Python and frontend dependencies with `make bootstrap`.
3. Run `make check`.
4. Start PostgreSQL, migrate to head, and validate real database behavior.
5. Exercise migration downgrade and upgrade recovery.
6. Create a non-sensitive persistence marker, stop and restart the service, and
   confirm the marker and schema revision survive.
7. Start the API, worker, and production dashboard on loopback.
8. Verify API liveness/readiness, dashboard rendering, safe JSON logs, and
   graceful worker/API/dashboard shutdown.
9. Sample warm idle resources and record measurement limits.
10. Stop PostgreSQL and Colima while preserving the durable volume.
11. Close the milestone checklist and propose—but do not begin—Milestone 2.

## Step-by-Step Tasks

1. Run `git status --short`, `colima status aios`, and `make doctor`.
2. Run `make bootstrap` from committed lockfiles.
3. Run `make check`.
4. Run `make services-up`, `make services-status`, and `make test-database`.
5. Run Alembic downgrade to `base`, upgrade to `head`, and inspect `current`.
6. Write a generated acceptance marker to a dedicated table using the migrator
   role under `aios_owner`; never reuse user data.
7. Run `make services-down`, restart, migrate, and verify the marker.
8. Start the API, worker, and dashboard as foreground-owned child processes.
9. Request the API live/ready routes and dashboard root over loopback.
10. Take five idle samples after warm-up; report process RSS and container
    memory separately to avoid claiming a precise unified-memory total.
11. Terminate child processes gracefully, remove only the acceptance marker
    table, stop services, and confirm the project VM is stopped.
12. Update this review, the benchmark report, roadmap, README, and `Task.md`.

## Acceptance Criteria

- [x] Repository begins clean and all project services are stopped.
- [x] Doctor and frozen bootstrap pass from committed version/lock files.
- [x] `make check` passes.
- [x] PostgreSQL starts healthy on `127.0.0.1` only.
- [x] Alembic downgrade and upgrade complete successfully.
- [x] Real PostgreSQL integration tests pass.
- [x] A generated marker survives a volume-preserving stop/restart.
- [x] API liveness and readiness return valid HTTP 200 contracts.
- [x] Worker starts and stops gracefully with safe structured logs.
- [x] The production dashboard renders and observes the local API.
- [x] Core idle resources are measured on the target Mac with limitations.
- [x] Acceptance-only database objects and processes are cleaned up.
- [x] PostgreSQL and Colima stop without deleting the named volume.
- [x] No model, browser, voice, RAG, agent, or cloud dependency is introduced.
- [x] Milestone 2 remains blocked on explicit owner approval.

## Acceptance Results

The exit exercise passed on 2026-07-30:

- frozen uv and pnpm dependency restoration completed without lock changes;
- `make check` passed 114 Python tests with 2 explicit database skips and 100%
  coverage, 28 frontend tests with 100% coverage, all static gates, five Python
  package builds, the optimized Next.js build, and production audit;
- 2 real PostgreSQL integration tests passed;
- Alembic moved from head to base and back to
  `0001_database_baseline (head)`;
- the generated marker `m1-exit-20260730` survived a volume-preserving
  stop/restart and its temporary table was subsequently removed;
- API live and ready routes returned HTTP 200 with validated contracts;
- the production dashboard returned HTTP 200 and rendered the local API online;
- direct SIGTERM produced a complete API shutdown and a correlated successful
  `worker.stopped` event;
- core idle measurements passed the provisional resource guardrail; see the
  [benchmark report](../operations/benchmarks/MILESTONE_1_CORE_IDLE.md);
- PostgreSQL, temporary processes, and Colima were stopped while the named
  volume remained intact.

### Known limitations and deferred risk

- The default API readiness composition currently returns an empty check list.
  The database readiness adapter is tested, but the deployable API does not yet
  inject it. Milestone 2 must compose PostgreSQL readiness before conversation
  persistence becomes user-facing.
- The Mac had 4,285.81 MiB of pre-existing encrypted swap usage. It did not
  grow during the five samples, but future model benchmarks require a cleaner,
  longer controlled window.
- This exercise verifies migration and volume recovery, not encrypted backup or
  isolated disaster restoration.
- Browser-driven dashboard testing remains deferred until Playwright is
  explicitly approved.

## Exit Decision

Milestone 1 is **accepted**. The repository has a reproducible, tested, locally
operable core platform and sufficient measured idle headroom to evaluate a
compact local model. Milestone 2 may begin only after explicit owner approval.

## Testing Strategy

Use the existing locked unit, contract, integration, build, policy, and
database gates. Runtime acceptance adds live loopback HTTP requests, process
signal/shutdown observation, migration rollback/forward recovery, and a
durable-volume marker. Resource sampling is observational and cannot replace
the workload benchmarks required when Ollama is introduced.

Any failure stops the exercise. Cleanup still terminates owned processes and
preserves durable state. Evidence records exact results and explicitly lists
deferred risks.

## Future Improvements

- Automate the acceptance path after service composition stabilizes.
- Add isolated encrypted backup and restore validation.
- Add browser-driven dashboard acceptance after Playwright approval.
- Add model-load, generation, cancellation, thermal, energy, and swap profiles.
- Add signed, machine-readable acceptance artifacts.

## References

- [Milestone 1 plan](MILESTONE_1_PLAN.md)
- [Master roadmap](MASTER_ROADMAP.md)
- [Quality commands and CI](../operations/QUALITY_AND_CI.md)
- [Resource budget](../operations/RESOURCE_BUDGET.md)
- [Data lifecycle and recovery](../data/DATA_LIFECYCLE.md)
- [PostgreSQL foundation](../database/POSTGRESQL_FOUNDATION.md)
- [Persistence and migrations](../database/PERSISTENCE_AND_MIGRATIONS.md)
- [Definition of Done](../standards/DEFINITION_OF_DONE.md)
