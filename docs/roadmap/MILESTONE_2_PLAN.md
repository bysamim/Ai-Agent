# Milestone 2 Plan: Local Model Gateway and Streaming Conversation

## Purpose

Milestone 2 will deliver the first complete local-AI product slice: a user can
create a conversation in the dashboard, send a message to a local model,
receive a typed streaming response, cancel generation, and later reopen the
durable conversation.

The milestone establishes reusable model and streaming foundations. It does not
introduce memory extraction, document RAG, autonomous agents, browser control,
voice, or cloud inference.

## Architecture

The core domain remains provider-neutral:

```text
dashboard chat
    │ HTTP + SSE
    ▼
conversation API ──> conversation application service ──> PostgreSQL
                              │
                              ▼
                    model gateway port
                              │
                 ┌────────────┴────────────┐
                 ▼                         ▼
        deterministic fake          Ollama adapter
                                          │
                                          ▼
                                approved local Qwen model
```

Provider event formats terminate inside the Ollama adapter. The application
uses versioned request, capability, token-event, completion, cancellation, and
failure contracts. Conversation persistence is transactional and independent
of the SSE connection, allowing future worker or cloud adapters without
changing domain behavior.

Only one heavyweight generation runs by default on the target M1/16 GB Mac.
Model installation, model selection, and large downloads require explicit
task-level approval.

## Folder Structure

```text
packages/
├── ai_engine/             # Provider-neutral model contracts and policies
├── streaming/             # Typed application event contracts
└── core/                  # Conversation identifiers and shared domain values
infrastructure/
├── model_runtime/         # Ollama adapter
└── database/              # Conversation repositories and migrations
apps/
├── api/                   # Conversation commands, queries, and SSE transport
├── dashboard/             # Chat experience
└── worker/                # Reserved for later durable background work
config/model-profiles/     # Safe non-secret local model profiles
scripts/benchmarks/        # Target-hardware model benchmarks
docs/
├── ai/
├── streaming/
└── operations/benchmarks/
tests/
├── contract/
├── integration/
└── unit/
```

Directories are created only by the task that owns an implemented vertical
slice; empty scaffolding is prohibited.

## Dependencies

Milestone 2 depends on the accepted Milestone 1 workspace, PostgreSQL,
observability, API/dashboard health contracts, and quality gates.

Expected additions, resolved and locked only in their owning tasks:

- Ollama native Apple Silicon runtime
- One benchmark-selected Qwen model and immutable local model metadata
- `httpx` streaming support if the existing locked client is insufficient
- SSE transport support using FastAPI/Starlette primitives unless a reviewed
  library provides material correctness benefits

LangGraph is intentionally deferred until the workflow framework milestone.
No cloud API key is required.

## Implementation Plan

### Sprint 1 — Model contracts

#### M2-S1-T1: Model gateway architecture and contracts

- Define generation requests, sampling policy, model capabilities, typed
  stream events, cancellation, errors, and resource admission interfaces.
- Document trust boundaries, prompt/content handling, and provider neutrality.
- Tests: value validation, event ordering, error mapping, cancellation, and
  resource policy.
- Commit: `feat(ai-engine): define local model gateway contracts`

#### M2-S1-T2: Deterministic model fake and conformance suite

- Implement a scripted async fake supporting chunks, completion, delay,
  cancellation, and injected failures.
- Create a reusable conformance suite for every future model adapter.
- Commit: `test(ai-engine): add deterministic gateway conformance`

### Sprint 2 — Ollama and hardware profile

#### M2-S2-T1: Install and secure Ollama runtime

- Verify the current official native Apple Silicon release and request explicit
  host-install approval.
- Bind locally, document lifecycle and storage, and add safe diagnostics.
- Do not download a model in the same task.
- Commit: `build(ai): provision local Ollama runtime`

#### M2-S2-T2: Ollama adapter

- Implement bounded HTTP streaming, capability discovery, timeout,
  cancellation, error normalization, and safe telemetry.
- Pass the gateway conformance suite using mocked transport plus opt-in live
  tests.
- Commit: `feat(ai-engine): add Ollama streaming adapter`

#### M2-S2-T3: Qwen profile selection and benchmark

- Compare explicitly approved compact candidates using fixed fixtures.
- Measure load memory, warm/cold latency, token rate, swap, cancellation, and
  thermal/interaction impact on the target Mac.
- Approve one default profile or stop if none fits the resource budget.
- Commit: `perf(ai): select measured local model profile`

### Sprint 3 — Conversation domain and persistence

#### M2-S3-T1: Conversation domain and migration

- Define conversation/message state, roles, ordering, lifecycle, ownership,
  optimistic concurrency, and reversible PostgreSQL schema.
- Add repository ports and SQLAlchemy adapters, then compose database readiness
  into the deployable API before exposing persistence.
- Commit: `feat(conversation): establish durable conversation model`

#### M2-S3-T2: Conversation application and REST contracts

- Add create/list/get/history use cases and message submission orchestration.
- Expose versioned APIs with pagination, idempotency, safe errors, and OpenAPI
  snapshot updates.
- Commit: `feat(conversation): add typed conversation API`

### Sprint 4 — Streaming generation

#### M2-S4-T1: SSE protocol and generation orchestration

- Add typed event IDs, token/delta events, terminal completion/failure,
  heartbeats, persistence checkpoints, and bounded backpressure.
- Keep provider details out of the public stream.
- Commit: `feat(streaming): add resilient conversation event stream`

#### M2-S4-T2: Cancellation, disconnect, and recovery

- Propagate cancellation to Ollama, handle disconnects, prevent duplicate
  completion, and define reconnect/replay behavior.
- Add controlled failure and process-restart integration tests.
- Commit: `feat(streaming): harden cancellation and recovery`

### Sprint 5 — Chat experience and exit

#### M2-S5-T1: Accessible chat dashboard

- Build conversation navigation, message timeline, composer, live generation,
  stop/retry controls, loading/empty/error states, and keyboard/accessibility
  behavior.
- Commit: `feat(dashboard): add local streaming chat`

#### M2-S5-T2: Milestone 2 end-to-end acceptance

- Exercise dashboard-to-Ollama streaming, persistence, reconnect,
  cancellation, controlled failures, and the selected resource profile.
- Record evidence and prepare the Milestone 3 proposal.
- Commit: `docs: record local chat acceptance`

## Step-by-Step Tasks

Every task must:

1. update its architecture/operations document before implementation;
2. declare objective, exact files, dependencies, risks, and acceptance criteria;
3. implement one bounded vertical slice;
4. add deterministic unit tests and relevant contract/integration tests;
5. validate redaction, cancellation, timeouts, and resource bounds;
6. update OpenAPI/event contracts when public behavior changes;
7. run focused tests followed by `make check`;
8. run real PostgreSQL/model tests only through explicit stateful targets;
9. update `Task.md`, commit atomically, and propose one next task.

Host installations, model downloads, and new milestones require separate owner
approval.

## Acceptance Criteria

- The domain depends on a model port, never Ollama-specific types.
- One measured Qwen profile fits the target Mac's approved resource envelope.
- Only loopback clients can reach Ollama, API, dashboard, or PostgreSQL.
- Conversation history is durable, ordered, scoped, and migration-safe.
- Streaming events are typed, ordered, observable, and resumable by policy.
- Cancellation releases generation resources within a measured bound.
- Disconnects and retries cannot silently duplicate durable messages.
- Model failures produce safe public errors without prompt or response leakage.
- The dashboard is accessible and clearly communicates streaming state.
- The complete local chat path passes controlled-failure and resource tests.
- Memory, RAG, autonomous tools, browser, voice, and cloud work remain absent.

## Testing Strategy

- Unit tests for domain values, model policies, event reducers, repositories,
  idempotency, and cancellation state machines.
- One reusable conformance suite for fake and Ollama gateways.
- Contract tests for OpenAPI and versioned SSE event fixtures.
- Real PostgreSQL integration tests for ordering, concurrency, rollback, and
  recovery.
- Mock-transport Ollama tests plus opt-in live model tests.
- Component accessibility tests and later browser end-to-end chat tests.
- Target-hardware benchmarks with fixed prompts, warm-up, repetitions, resource
  samples, cancellation, and raw evidence.
- Full regression through `make check` at every task boundary.

## Future Improvements

- Remote/cloud model adapters behind the same gateway
- Multiple local profiles and automatic safe downgrade
- Durable queued generation and multi-device reconnect
- Structured output and tool-call capabilities
- Prompt caching and context compaction
- Conversation import/export and advanced search

## References

- [Master roadmap](MASTER_ROADMAP.md)
- [Milestone 1 exit review](MILESTONE_1_EXIT_REVIEW.md)
- [System architecture](../architecture/SYSTEM_ARCHITECTURE.md)
- [Resource budget](../operations/RESOURCE_BUDGET.md)
- [Network security](../security/NETWORK_SECURITY.md)
- [Threat model](../security/THREAT_MODEL.md)
- [Data lifecycle](../data/DATA_LIFECYCLE.md)
- [Observability foundation](../operations/OBSERVABILITY_FOUNDATION.md)
- [Definition of Done](../standards/DEFINITION_OF_DONE.md)
