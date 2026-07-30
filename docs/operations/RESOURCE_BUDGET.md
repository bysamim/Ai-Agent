# Local Resource Budget and Benchmark Protocol

## Purpose

This document defines provisional operating limits for AI-OS on a MacBook Air
M1 with 16 GB unified memory and 512 GB storage. It prevents optional AI,
browser, document, and voice workloads from making the machine unusable.

The values below are engineering guardrails, not measured claims. Every
provisional limit must be confirmed or revised with recorded target-machine
benchmarks when the relevant service is implemented.

The first core-platform observation is now recorded in the
[Milestone 1 core idle baseline](benchmarks/MILESTONE_1_CORE_IDLE.md).
API, worker, production dashboard, PostgreSQL, and exposed Colima host
processes remained materially below the provisional 3 GiB core-idle guardrail.
This does not validate any model or AI workload profile.

## Architecture

### Resource control plane

Resource policy belongs in application configuration and scheduling, not inside
individual agents. The API accepts and streams work; the worker schedules
resource classes through bounded queues; adapters expose model and process
telemetry.

Work is classified as:

- **Interactive:** chat, retrieval, approval, and cancellation paths
- **Background:** ingestion, embedding, indexing, cleanup, and analytics
- **Exclusive:** model load, OCR batch, browser-heavy workflow, media
  processing, and future voice or video work that risks memory pressure

Interactive work has priority without bypassing safety or starving durable
background work indefinitely.

### Provisional memory envelope

AI-OS must leave headroom for macOS and the user's ordinary applications.
Because unified memory is shared by CPU and GPU, model memory is not an
independent GPU allocation.

| Runtime state | Provisional AI-OS working-set target |
|---|---:|
| Core idle: API, worker, dashboard dev/runtime, PostgreSQL | ≤ 3 GB |
| Interactive generation profile, excluding macOS | ≤ 10 GB total |
| Short controlled peak | ≤ 12 GB total |
| Remaining safety headroom | ≥ 4 GB preferred |

Memory pressure, swap growth, thermal throttling, and user-visible
responsiveness determine pass/fail; a process RSS sum alone is insufficient.
Sustained yellow/red macOS memory pressure or unbounded swap growth fails the
profile even when an individual limit appears satisfied.

### Provisional concurrency

Default maximums:

| Work class | Limit | Notes |
|---|---:|---|
| Heavy generation | 1 | One loaded heavyweight generation model |
| Embedding batches | 1 | Paused or throttled during interactive generation |
| Reranking | 1 | Optional and context bounded |
| Document extraction | 1 | Parser-specific time and size limits |
| OCR | 1 | Exclusive with other high-pressure work by default |
| Playwright browser contexts | 1 | Isolated, time bounded |
| Durable worker jobs | 2 | Only one may be resource-heavy |
| Voice STT/TTS | 1 session | Future; other exclusive work may pause |

Higher limits require benchmark evidence and a configuration profile. Agents
cannot raise concurrency.

### Model profiles

Model selection remains configuration and capability based:

- **Compact:** lowest latency and memory; routine classification and chat
- **Balanced:** default interactive quality within the memory envelope
- **Quality:** opt-in, slower, may require other optional services to unload
- **Embedding:** small dedicated model, batched and unloadable
- **Reranking:** optional; enabled only when measured benefit exceeds cost

Exact model names, quantizations, context sizes, and keep-alive behavior are
selected during the model gateway milestone. A profile is rejected if it needs
sustained unsafe swap or leaves the UI unresponsive.

### Context and workload budgets

- Each inference request declares maximum input, reserved output, retrieved
  evidence, tool-result, and system-instruction token budgets.
- Retrieval truncates or summarizes evidence rather than exceeding the model
  profile.
- Uploads have type, compressed/uncompressed size, page, row, pixel, and
  processing-time limits.
- Long documents are processed incrementally with durable checkpoints.
- Cancellation propagates to model, parser, browser, and worker adapters.
- Background jobs yield when an interactive workload needs the exclusive
  resource class.

### Disk budget

At least 15% of the internal disk or 50 GB, whichever is larger, should remain
free before starting large ingestion or model downloads. Initial AI-OS
allocation alarms:

| Category | Warning action |
|---|---|
| PostgreSQL and indexes | Alert on abnormal weekly growth; require backup before compaction |
| Source documents/artifacts | Enforce configured project quotas and retention |
| Models | Inventory size and last use; explicit confirmation before large download |
| Logs/events | Rotate by size and age; preserve audit policy |
| Browser/test caches | Safe cleanup after retention period |
| Backups | Separate quota and at least one copy outside the live data directory |

No cleanup job may delete user sources, durable memories, or the only valid
backup merely to regain space.

## Folder structure

Future implementation ownership:

```text
config/resource-profiles/       # Committed non-secret profiles
packages/core/resource_policy/  # Scheduling policy and value objects
infrastructure/observability/   # macOS/process metrics adapters
scripts/benchmarks/             # Reproducible benchmark entry points
docs/operations/benchmarks/     # Versioned benchmark reports
```

## Dependencies

The protocol will use stable operating-system and process telemetry, Ollama
model metadata, application metrics, PostgreSQL statistics, and repeatable load
fixtures. Tool selection is deferred until bootstrap; benchmark logic must not
require a cloud service.

## Implementation plan

1. Capture an idle machine baseline before services are installed.
2. Measure core services individually and together.
3. Benchmark candidate model profiles with fixed prompts and context sizes.
4. Measure contention with retrieval, embedding, browser, and ingestion work.
5. Define alert thresholds and scheduler admission rules from evidence.
6. Re-run the suite after dependency, model, or operating-system changes.

## Step-by-step tasks

For each benchmark:

1. Record hardware, macOS, power state, thermal conditions, installed versions,
   model digest, quantization, and configuration.
2. Close unrelated heavy applications or record them explicitly.
3. Run a warm-up that is excluded from measurements.
4. Run at least five representative repetitions.
5. Capture median and p95 latency, time to first token, tokens per second, peak
   memory, memory pressure, swap delta, CPU, energy impact, errors, and disk
   growth where relevant.
6. Test cancellation and recovery after resource exhaustion.
7. Store raw results and a summarized decision report.
8. Approve, reject, or constrain the profile.

## Acceptance criteria

- Core idle and interactive profiles stay within confirmed memory limits.
- The dashboard and cancellation path remain responsive during long work.
- No default profile permits concurrent heavyweight generation.
- Sustained swap growth and red memory pressure fail a test.
- Storage quotas and minimum-free-space admission checks protect the machine.
- All published performance claims link to reproducible benchmark evidence.

## Testing strategy

- Unit-test budget calculation, priority, admission, and downgrade policies.
- Integration-test scheduler behavior with synthetic resource telemetry.
- Load-test interactive and background contention.
- Test disk-low, memory-pressure, cancellation, worker-crash, and model-unload
  recovery.
- Maintain one short smoke benchmark and one extended target-hardware suite.

## Future improvements

- Adaptive scheduling using observed memory pressure
- Energy-aware operation on battery power
- Remote worker offload behind the existing resource scheduler
- Hardware profiles for newer Apple Silicon and dedicated GPU hosts

## References

- [System architecture](../architecture/SYSTEM_ARCHITECTURE.md)
- [Technology decisions](../architecture/TECHNOLOGY_DECISIONS.md)
- [Definition of Done](../standards/DEFINITION_OF_DONE.md)
