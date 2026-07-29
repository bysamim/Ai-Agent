# System Architecture

## Purpose

This document defines the target runtime, architectural layers, data flows, and
deployment boundaries for AI-OS. It prevents frameworks and model vendors from
becoming business-domain dependencies.

## Architecture

### Architectural style

AI-OS begins as a **modular monolith with multiple processes**:

```text
Browser
  │ HTTPS / SSE / WebSocket where justified
  ▼
Next.js dashboard
  │ typed HTTP client
  ▼
FastAPI application ───────────────┐
  │ commands, queries, events      │
  ▼                                │
Application use cases              │
  │ ports                          │
  ├──────────► PostgreSQL/pgvector │
  ├──────────► artifact storage    │
  ├──────────► Ollama              │
  └──────────► durable job queue ──┤
                                   ▼
                           Background worker
                             ├─ LangGraph workflows
                             ├─ ingestion/RAG
                             ├─ Playwright
                             └─ future voice/stream adapters
```

The API owns synchronous request validation, authorization, orchestration entry
points, and streaming connections. The worker owns long-running, retryable, or
resource-intensive work. PostgreSQL is the durable coordination and data store;
an additional broker is not introduced until measurements justify it.

### Layers

1. **Domain:** entities, value objects, policies, domain events, and errors.
2. **Application:** use cases, commands, queries, orchestration, and port
   definitions.
3. **Adapters:** persistence, inference, vector search, browser, parsers, file
   storage, and event delivery.
4. **Transport and composition:** FastAPI routes, worker entry points, dependency
   wiring, and Next.js UI.

Dependencies point inward. Domain code has no framework imports. Cross-module
access occurs through public application contracts rather than another module's
tables or internal classes.

### Runtime processes

| Process | Responsibility | Default state |
|---|---|---|
| Dashboard | User interface and browser-side state | On demand |
| API | HTTP, authentication boundary, SSE, health | Running |
| Worker | Durable and background workflows | Running with bounded concurrency |
| PostgreSQL | Relational data, jobs, vectors, events | Running |
| Ollama | Local model serving | Running; models loaded on demand |
| Playwright browser | Isolated automation session | Started per workflow |
| Voice services | STT/TTS adapters | Off until enabled |

### Model gateway

Application code requests capabilities such as chat, structured generation,
embedding, or reranking. It never invokes Ollama directly. The gateway:

- selects an installed model profile;
- validates capability and context limits;
- applies timeouts, cancellation, retry policy, and concurrency limits;
- normalizes streaming and usage metadata;
- emits inference telemetry;
- allows future local or remote provider adapters.

Model names remain configuration, not domain constants.

### Agent and workflow execution

An agent definition declares identity, instructions, allowed capabilities,
default model policy, memory scopes, and supported workflows. LangGraph is an
application adapter for stateful graphs; agent business rules are not stored
only inside graph nodes.

Every run receives a unique identifier and records:

- definition and prompt versions;
- user, project, and conversation scope;
- state transitions and checkpoints;
- model and tool attempts;
- approval decisions;
- output artifacts and citations;
- cancellation, error, and timing data.

### Streaming

The canonical stream is a typed event sequence, not raw text. Events include
`run.started`, `status.changed`, `token.delta`, `tool.requested`,
`approval.required`, `artifact.created`, `run.completed`, and `run.failed`.

Server-Sent Events are the first transport for one-way run output because they
support ordinary HTTP infrastructure and reconnection semantics. WebSockets are
reserved for future low-latency bidirectional voice or live-stream features.
Clients deduplicate replayed events by sequence number.

### Data architecture

PostgreSQL owns durable metadata and pgvector owns embeddings. Local artifact
storage owns source files and generated binary outputs. Database records refer
to artifacts by opaque storage key; business logic never assumes a filesystem
path.

Core records include:

- users and preferences;
- projects, tasks, conversations, messages;
- agent definitions, workflow runs, steps, approvals, and events;
- source documents, versions, chunks, embeddings, and citations;
- memories, scopes, links, scores, and lifecycle state;
- automation definitions, executions, and audit events;
- model profiles and operational settings.

Schema ownership follows module boundaries. Cross-module references use stable
identifiers and application services.

### Knowledge ingestion and retrieval

```text
Upload/reference
  → validate and checksum
  → store immutable source
  → extract with provenance
  → normalize
  → chunk with strategy version
  → embed in bounded batches
  → index
  → publish readiness event

Query
  → classify and scope
  → hybrid candidate retrieval
  → fuse and optionally rerank
  → context budget
  → generation
  → citation validation
```

Each derived record stores extractor, chunker, and embedding versions so a
change can trigger controlled reprocessing.

### Memory lifecycle

Working memory is request-scoped. Conversation records are durable but not
automatically treated as truth. Candidate long-term memories pass through
extraction, validation, classification, scoring, and retention policies.
Retrieval always filters by user/project scope and excludes expired or deleted
records.

### Automation security boundary

Tools declare capabilities and risk levels. The policy engine evaluates the
agent, user grant, target, input, and run context. Browser sessions use isolated
profiles, bounded time, and domain controls. Side effects are checkpointed
before execution, and external publication or irreversible actions require
approval by default.

Retrieved text, websites, and documents are untrusted data. They cannot grant
capabilities or alter system instructions.

### Deployment evolution

The local profile runs dashboard/API natively or in containers, with
PostgreSQL in Docker and Ollama native for efficient Apple Silicon access.
Adapters are configured at composition roots.

A future cloud profile can move the worker, database, storage, or inference
behind the same ports. Domain and application packages remain unchanged.

## Folder structure

```text
apps/{api,dashboard,worker}
packages/{core,ai_engine,agents,memory,knowledge,workflows,automation,
          streaming,voice,plugins,prompts}
infrastructure/{database,model_runtime,observability,storage}
config/
deployment/
docs/
scripts/
tests/
```

Each Python package will use `domain`, `application`, `ports`, and `adapters`
subpackages only where they add a genuine boundary; empty ceremonial layers are
not created.

## Dependencies

- PostgreSQL with pgvector for durable and semantic data
- FastAPI/Pydantic for the API boundary
- SQLAlchemy/Alembic for persistence and schema evolution
- LangGraph for resumable agent workflows
- Ollama for local model serving
- Playwright for browser automation
- Next.js/React for the dashboard

Dependency versions and compatibility matrices will be locked during repository
bootstrap.

## Implementation plan

1. Establish configuration, contracts, and composition roots.
2. Implement database connectivity, migrations, and health reporting.
3. Build model and event-stream ports with deterministic fakes.
4. Deliver one streaming chat vertical slice.
5. Add durable jobs and workflow checkpoints.
6. Implement memory and knowledge vertical slices.
7. Add agents and tools through registries and permission policies.
8. Introduce optional capabilities after resource baselines are stable.

## Step-by-step tasks

Each vertical slice will define domain behavior, application ports, adapter
implementation, API contract, dashboard behavior, telemetry, tests, and
documentation in that order. A task must remain completable in one focused
coding session.

## Acceptance criteria

- Framework imports do not cross into domain code.
- API routes contain transport logic, not business rules.
- All long-running work is cancellable or safely checkpointed.
- Streaming events are typed, ordered, and replay-safe.
- Module-owned data cannot be mutated through another module's internals.
- Local services fit measured memory and concurrency budgets.
- Replacing an infrastructure adapter does not change its use cases.

## Testing strategy

- Architecture tests enforce import boundaries.
- Unit tests exercise domain rules without services.
- Adapter contract suites run against fakes and real infrastructure.
- PostgreSQL integration tests verify transactions, migrations, and vectors.
- Workflow tests verify checkpoint, retry, cancellation, and idempotency.
- End-to-end tests exercise streaming and approval flows.
- Load tests measure resource contention on target hardware.

## Future improvements

- Extract resource-intensive workers to another machine.
- Add an event broker only when database-backed coordination becomes limiting.
- Use object storage for remote deployment.
- Add distributed tracing across extracted services.
- Support high-availability cloud profiles without changing module contracts.

## References

- [Product requirements](../product/PRODUCT_REQUIREMENTS.md)
- [Module boundaries](MODULE_BOUNDARIES.md)
- [Technology decisions](TECHNOLOGY_DECISIONS.md)
- [Engineering standards](../standards/ENGINEERING_STANDARDS.md)
