# ADR-0001: Start as a Process-Separated Modular Monolith

- **Status:** Accepted
- **Date:** 2026-07-29
- **Owners:** AI-OS owner
- **Decision scope:** System architecture
- **Supersedes:** Not applicable

## Purpose

Choose a deployable architecture that preserves module boundaries and future
cloud extraction without exceeding the operating capacity of the target Mac.

## Architecture

Deploy a Next.js dashboard, FastAPI API, background worker, PostgreSQL, and
native Ollama as a small process set. Organize business capabilities as modules
with inward dependencies and explicit ports. Modules cannot mutate another
module's tables or import internal adapters.

## Decision

Use a process-separated modular monolith. Do not introduce per-module services,
a service mesh, or a broker until profiling and organizational scale justify
them.

## Consequences

- Lower idle memory, operational complexity, and failure surface
- Transactional consistency through one PostgreSQL deployment
- Architecture tests must enforce boundaries normally reinforced by networks
- High-pressure work can later move behind existing ports to a remote worker

## Folder structure

Deployables live under `apps`; modules under `packages`; adapters under
`infrastructure`; composition roots alone connect implementations.

## Dependencies

FastAPI, Next.js, PostgreSQL/pgvector, Ollama, and a background worker runtime.
An additional broker is explicitly excluded from the initial foundation.

## Implementation plan

Bootstrap deployables independently, add architecture boundary tests, then
deliver vertical slices through public module contracts.

## Step-by-step tasks

1. Establish workspace and import rules.
2. Bootstrap API/dashboard/worker health.
3. Add PostgreSQL-backed coordination.
4. Measure before extracting any service.

## Acceptance criteria

- Domain/application code has no infrastructure framework dependencies.
- Deployables start and stop independently.
- Cross-module calls use public application contracts.
- The core idle profile meets the resource budget.

## Testing strategy

Use import-boundary tests, contract tests, integration tests, process health
tests, and target-hardware resource measurements.

## Future improvements

Extract an independently scaling worker or provider only when metrics show a
clear reliability or capacity benefit.

## References

- [System architecture](../architecture/SYSTEM_ARCHITECTURE.md)
- [Resource budget](../operations/RESOURCE_BUDGET.md)
