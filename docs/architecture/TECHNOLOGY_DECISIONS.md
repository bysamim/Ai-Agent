# Technology Decisions

## Purpose

This document records foundational choices and their tradeoffs. Each decision
may later be superseded by a dated Architecture Decision Record (ADR); changes
must preserve the relevant application contracts.

## Architecture

### TD-001: Modular monolith before microservices

**Decision:** Deploy a Next.js dashboard, FastAPI API, worker, PostgreSQL, and
Ollama as a small set of processes while organizing business capabilities as
strict modules.

**Reason:** The target machine cannot justify per-capability services, brokers,
and duplicated runtimes. Clean module ports retain a path to later extraction.

**Consequence:** Architecture tests and code review must enforce boundaries that
network boundaries would otherwise impose.

### TD-002: PostgreSQL and pgvector are the durable system of record

**Decision:** Use PostgreSQL for transactional data, workflow coordination, and
vector metadata, with pgvector for semantic search.

**Reason:** One operational datastore reduces local resource use and provides
transactions, indexing, and a future managed-cloud path.

**Consequence:** SQLite may appear only in isolated tests or explicitly
temporary tooling. Production behavior must be tested against PostgreSQL.

### TD-003: Ollama behind a provider-neutral gateway

**Decision:** Ollama is the initial adapter. Application code targets inference
capabilities, not Ollama APIs or specific Qwen model names.

**Reason:** Local Apple Silicon inference is required, while model availability
and future hardware will change.

**Consequence:** Streaming, structured output, embeddings, model metadata,
timeouts, and errors require normalized contracts.

### TD-004: LangGraph is a workflow adapter

**Decision:** Use LangGraph for stateful agent graphs and checkpoints, but keep
domain policy and tool authorization in ordinary application services.

**Reason:** Workflows benefit from graph semantics without allowing a framework
to become the only expression of business behavior.

**Consequence:** Graph nodes remain thin and testable; state schemas are
versioned.

### TD-005: SSE first for text and run events

**Decision:** Use Server-Sent Events for initial chat and workflow streaming.
Introduce WebSockets when bidirectional low-latency audio or live control needs
them.

**Reason:** SSE has simpler reconnection and operational behavior for one-way
streams.

**Consequence:** Events need persistent sequence identifiers, keepalives,
reconnection behavior, and cancellation through a separate command.

### TD-006: Database-backed durable jobs initially

**Decision:** Use PostgreSQL job records with safe claiming, leases, retries,
and idempotency before adopting Redis or a message broker.

**Reason:** This avoids another always-on service on 16 GB RAM.

**Consequence:** Queue throughput must be measured. A broker adapter can replace
coordination if future scale warrants it.

### TD-007: Native inference, containerized infrastructure

**Decision:** Prefer native Ollama for Metal acceleration. Run PostgreSQL in
Docker for reproducibility. Support native dashboard/API processes during
development and container profiles for integration testing.

**Reason:** This balances Apple Silicon performance with deterministic
infrastructure.

**Consequence:** Host/container networking and health checks must be documented
and tested.

### TD-008: Hardware-aware model profiles

**Decision:** Configuration defines small, balanced, and quality profiles.
Only one heavyweight generation model is loaded by default; embedding and
reranking operate in bounded batches and optional components unload when idle.

**Reason:** Unified memory is shared by macOS, inference, containers, browsers,
and applications.

**Consequence:** Exact Qwen and embedding model variants are chosen through
benchmarks, not hardcoded in architecture documents.

### TD-009: Artifact abstraction over direct paths

**Decision:** Documents and generated media are accessed through an artifact
storage port using opaque keys.

**Reason:** Local filesystem storage is appropriate now; cloud object storage
must not require a domain rewrite.

**Consequence:** Adapters must provide atomic writes, checksums, metadata,
streaming reads, and deletion behavior.

### TD-010: Explicit API contracts

**Decision:** OpenAPI is authoritative for HTTP boundaries. TypeScript clients
are generated or validated from the contract rather than manually duplicating
request types.

**Reason:** This reduces drift between FastAPI and Next.js.

**Consequence:** Breaking API changes require versioning and migration notes.

### TD-011: Security boundaries for tools and retrieved content

**Decision:** Tool capabilities and approvals are enforced by application
policy. Model text, retrieved documents, and websites are untrusted inputs.

**Reason:** Prompt instructions cannot be a reliable authorization boundary.

**Consequence:** Every side-effecting tool declares risk metadata and is checked
outside the model.

## Folder structure

Decision records will live in `docs/decisions/` using a numbered ADR template.
This initial document seeds the ADR backlog; it does not replace individual
records once implementation begins.

## Dependencies

Technology choices imply PostgreSQL/pgvector, Ollama, Docker, Python/FastAPI,
SQLAlchemy/Alembic, LangGraph, Next.js/React, and Playwright. Exact versions
remain deferred to reproducible bootstrap tasks.

## Implementation plan

1. Create the ADR template and convert implementation-sensitive decisions.
2. Benchmark model profiles on the target Mac.
3. Validate PostgreSQL job claiming and vector behavior.
4. Prototype SSE reconnect and cancellation semantics.
5. Record evidence and amend decisions when constraints change.

## Step-by-step tasks

Each technology task must document alternatives, measurable evaluation criteria,
the chosen version, operational impact, rollback path, and acceptance evidence.

## Acceptance criteria

- Runtime frameworks remain replaceable behind application ports.
- Every always-on service has a measured need.
- No model identifier or secret is hardcoded in business logic.
- Technology changes are traceable through ADRs.
- Decisions reflect the 16 GB unified-memory constraint.

## Testing strategy

- Benchmark time to first token, throughput, memory pressure, and load/unload
  behavior for model profiles.
- Run database integration tests against supported PostgreSQL versions.
- Contract-test alternate adapters with the same suite.
- Exercise stream reconnect, duplicate delivery, cancellation, and failure.
- Profile concurrent inference, ingestion, and browser activity.

## Future improvements

- Remote inference and managed database profiles
- Dedicated broker when durable-job measurements require it
- GPU-aware scheduling across devices
- Alternative vector indexes behind the retrieval port

## References

- [System architecture](SYSTEM_ARCHITECTURE.md)
- [Master roadmap](../roadmap/MASTER_ROADMAP.md)
