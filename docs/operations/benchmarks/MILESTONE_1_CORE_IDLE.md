# Milestone 1 Core Idle Baseline

## Purpose

This report records the first measured warm-idle baseline for the Milestone 1
AI-OS services on the target Mac. It establishes whether the core platform has
enough resource headroom to begin local-model evaluation.

It is not a model-performance benchmark and does not predict generation,
embedding, document, browser, or voice workloads.

## Architecture

The measured profile contained:

- FastAPI API served by Uvicorn on `127.0.0.1:8000`;
- the asynchronous worker with no registered workload components;
- the optimized Next.js dashboard on `127.0.0.1:3000`;
- PostgreSQL 17 with pgvector 0.8.2 in the bounded Colima VM;
- Colima host agent, Apple Virtualization process, and SSH multiplexer.

API, worker, and dashboard launcher/child processes were grouped by parent PID.
PostgreSQL was measured with Docker stats. Colima host processes were inspected
separately because virtualization and container accounting may overlap.

## Folder Structure

```text
docs/operations/
├── RESOURCE_BUDGET.md
└── benchmarks/
    └── MILESTONE_1_CORE_IDLE.md
```

Temporary process logs and the fetched dashboard page were written under
`/private/tmp` and were not committed.

## Dependencies

| Item | Measured value |
|---|---|
| Date | 2026-07-30 |
| Hardware | MacBook Air M1, arm64 |
| Unified memory | 16 GiB |
| macOS | 26.5.2, build 25F84 |
| Power | Battery, 95%, discharging at inventory time |
| Free internal storage | 313.4 GiB |
| Python | CPython 3.13.14 |
| Node.js | 24.18.1 |
| pnpm | 10.34.5 |
| Colima | 0.10.3, Apple Virtualization |
| Docker | 29.6.2 |
| PostgreSQL image | PostgreSQL 17 / pgvector 0.8.2, digest pinned |

Other user applications were not closed. This is a representative development
machine observation, not a controlled laboratory benchmark.

## Implementation Plan

1. Build the production dashboard and start all core services.
2. Warm the dashboard with a request that also reaches API liveness.
3. Confirm live and ready API contracts.
4. Wait for startup work to settle.
5. Capture five samples approximately two seconds apart.
6. Record process RSS/CPU, container memory/CPU, swap, and macOS free-memory
   percentage.
7. Shut down and verify service lifecycle behavior.

## Step-by-Step Tasks

1. Start PostgreSQL through `make services-up`.
2. Start `.venv/bin/aios-api`, `.venv/bin/aios-worker`, and the production
   dashboard.
3. Request `/api/v1/health/live`, `/api/v1/health/ready`, and dashboard `/`.
4. Use `ps` for the six application launcher/child processes.
5. Use `docker stats --no-stream` for PostgreSQL.
6. Use `sysctl vm.swapusage` and `memory_pressure -Q` for host context.
7. Inspect Colima host processes once after warm-up.
8. Send SIGTERM directly to API and worker and verify graceful logs.

## Results

Five warm samples produced:

| Component | RSS or container memory |
|---|---:|
| API launcher + server | 35.0 MiB |
| Worker launcher + process | 30.6 MiB |
| Dashboard pnpm + Next.js server | 110.4–110.9 MiB |
| Host application subtotal | 176.0–176.5 MiB |
| PostgreSQL container | 19.26–19.27 MiB |
| Colima host agent | 66.7 MiB |
| Apple Virtualization process | 338.5 MiB |
| Colima SSH multiplexer | 1.3 MiB |

The naive sum of these independently exposed counters is approximately
601.8–602.3 MiB. It is a conservative orientation value, not a unified-memory
working-set measurement: Docker container memory and the Apple Virtualization
process can represent overlapping guest memory, and RSS can include shared
pages.

Observed CPU after warm-up:

- API/worker/dashboard launchers and worker were 0.0% in all samples.
- API server decayed from 0.3% to 0.1%.
- Next.js server was 0.0%.
- PostgreSQL samples were 3.09%, 0.01%, 0.80%, 0.00%, and 0.00%; the first
  sample includes measurement/request activity.
- The Apple Virtualization process was 1.2% at its separate observation.

Host context:

- macOS reported 48–51% system-wide memory free.
- Encrypted swap was already 4,285.81 MiB used before sampling and remained
  exactly unchanged across all five samples.
- No claim is made that AI-OS caused the pre-existing swap usage.
- The dashboard returned HTTP 200 and rendered the local API as online.

## Acceptance Criteria

- [x] API, worker, dashboard, and PostgreSQL run concurrently.
- [x] API live and ready endpoints return HTTP 200.
- [x] Dashboard returns HTTP 200 and displays local API online.
- [x] Warm core-service observations are materially below the provisional
      3 GiB core-idle guardrail, even using the conservative naive sum.
- [x] Swap does not grow across the five-sample window.
- [x] System-wide free-memory percentage remains stable without red-pressure
      evidence.
- [x] API and worker shut down successfully on SIGTERM.
- [x] Measurement limitations and uncontrolled host conditions are explicit.

## Testing Strategy

This baseline is an observational acceptance measurement, supported by the
full automated repository suite and real PostgreSQL integration tests. It must
be repeated under controlled conditions when model profiles are benchmarked.
Future benchmarks must add longer sampling, warm/cold repetitions, energy,
thermal state, latency percentiles, cancellation timing, and swap deltas.

## Future Improvements

- Capture machine-readable time-series data.
- Measure unique/private footprint to reduce RSS/shared-memory ambiguity.
- Record thermal and energy metrics with approved macOS tooling.
- Compare plugged-in and battery operation.
- Establish pre/post-service host baselines with unrelated applications closed.
- Add Ollama/model load and generation profiles in Milestone 2.

## References

- [Resource budget](../RESOURCE_BUDGET.md)
- [Milestone 1 exit review](../../roadmap/MILESTONE_1_EXIT_REVIEW.md)
- [PostgreSQL foundation](../../database/POSTGRESQL_FOUNDATION.md)
- [Observability foundation](../OBSERVABILITY_FOUNDATION.md)
