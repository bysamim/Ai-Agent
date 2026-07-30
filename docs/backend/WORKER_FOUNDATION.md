# Worker Foundation

## Purpose

This document defines the background worker process boundary before durable
jobs, database coordination, LangGraph, tools, or AI execution exist. The
foundation provides deterministic startup, readiness, cooperative shutdown,
cancellation-safe cleanup, component ordering, and safe execution metadata.

## Architecture

The worker is an independent uv workspace deployable:

```text
process entry point
  → typed WorkerSettings
  → immutable WorkerContext
  → WorkerRuntime
      → start injected components in declaration order
      → publish ready state
      → await ShutdownSignal
      → stop started components in reverse order
      → publish stopped or failed state
```

Business modules will later provide components or job-loop adapters. The worker
runtime owns process lifecycle only and imports no database, workflow, browser,
model, or agent framework.

### Lifecycle

Allowed states:

```text
created → starting → ready → stopping → stopped
                   ↘ failed
         ↘ stopping
```

Unexpected startup or cleanup failures produce `failed`. Invalid transitions
raise a typed lifecycle error. Readiness is true only in `ready` while shutdown
has not been requested.

### Components

A `WorkerComponent` has a stable safe name plus asynchronous `start(context)`
and `stop()` methods. Startup happens in declaration order. Only successfully
started components are stopped, and teardown happens in reverse order.

Cleanup continues when one component fails so a faulty adapter cannot prevent
other resources from closing. The runtime then ends in `failed` and raises a
safe aggregate worker error chained from the first cleanup exception.

### Shutdown and cancellation

`ShutdownSignal` wraps an `asyncio.Event`, stores the first safe reason, and is
idempotent. SIGINT and SIGTERM request cooperative shutdown through the signal.

Task cancellation requests shutdown, enters stopping, cleans up all started
components, reaches stopped when cleanup succeeds, and then re-raises
`CancelledError` so supervisors retain correct cancellation semantics.

### Execution context

Each process run receives:

- canonical UUID instance identifier;
- service name and package version;
- environment;
- timezone-aware UTC start time.

The context is immutable and exposes an allowlisted dictionary suitable for
structured logging. It contains no credentials, document content, machine path,
or arbitrary environment dump.

### Process entry point

The composition root creates settings, context, signal, and an empty initial
component list. OS signal handlers are installed only while the worker runs and
are removed during teardown. Importing or constructing the worker creates no
task, connection, or signal handler.

## Folder structure

```text
apps/worker/
├── pyproject.toml
└── src/aios_worker/
    ├── __init__.py
    ├── config.py
    ├── context.py
    ├── lifecycle.py
    ├── main.py
    ├── runtime.py
    └── shutdown.py
tests/
├── integration/worker/test_runtime.py
└── unit/worker/
    ├── test_config.py
    ├── test_context.py
    ├── test_lifecycle.py
    ├── test_main.py
    └── test_shutdown.py
```

## Dependencies

The worker depends on `aios-core`, `aios-observability`, and Pydantic Settings.
Lifecycle behavior otherwise uses the Python standard library. No queue,
database, scheduler, graph, inference, browser, or vendor logging framework is
introduced.

## Implementation plan

1. Add the worker package and immutable typed settings.
2. Add execution context, lifecycle state machine, and shutdown signal.
3. Implement ordered component startup and reverse cleanup.
4. Add OS signal composition without import-time side effects.
5. Test normal, failure, cancellation, and invalid-transition paths.
6. Run one real subprocess SIGTERM smoke test.

## Step-by-step tasks

1. Define stable lifecycle and error types.
2. Define component, context, and shutdown contracts.
3. Implement runtime cleanup invariants.
4. Compose an empty worker process.
5. Unit-test values and transitions.
6. Integration-test ordering, readiness, failure, and cancellation.
7. Validate real startup, signal shutdown, and exit status.

## Acceptance criteria

- Import and construction have no process side effect.
- Settings are immutable, prefixed, validated, and contain no secrets.
- Readiness is false before startup, during shutdown, and after failure.
- Components start in order and every started component receives reverse-order
  cleanup.
- Shutdown requests are idempotent and preserve the first reason.
- Task cancellation never bypasses cleanup.
- Execution context is immutable, UTC, UUID-based, and safe to log.
- SIGINT/SIGTERM trigger graceful exit with no persistent job state.
- No durable job, database, LangGraph, model, or automation code is introduced.

## Testing strategy

- Unit-test settings defaults, overrides, validation, and immutability.
- Unit-test all legal and illegal lifecycle transitions.
- Unit-test shutdown idempotency and wait behavior.
- Verify context identifiers, UTC timestamps, and allowlisted serialization.
- Integration-test startup/cleanup order and readiness snapshots.
- Inject startup and cleanup failures.
- Cancel an active runtime and verify teardown plus propagated cancellation.
- Start the actual entry point, deliver SIGTERM, and verify clean exit.

## Observability

Worker start and stop boundaries now emit sanitized single-line JSON with one
run correlation identifier and safe build metadata. Component inputs, raw
exceptions, and environment mappings are not logged.

## Future improvements

- PostgreSQL-backed durable job claiming and leases
- LangGraph workflow component and checkpoints
- Resource metrics through the shared telemetry contract
- Resource-aware concurrency and job admission
- Worker heartbeat and API-visible operational state

## References

- [System architecture](../architecture/SYSTEM_ARCHITECTURE.md)
- [Resource budget](../operations/RESOURCE_BUDGET.md)
- [Engineering standards](../standards/ENGINEERING_STANDARDS.md)
- [API foundation](API_FOUNDATION.md)
