# Model Gateway Contracts

## Purpose

This document defines the provider-neutral model boundary for AI-OS. It lets
conversation, agent, memory, knowledge, and future cloud-capable modules request
model capabilities without importing Ollama types, model identifiers, HTTP
payloads, or infrastructure errors.

This task defines contracts and policies only. It does not install Ollama,
download a model, open a network connection, generate text, or claim model
performance.

## Architecture

The AI engine owns normalized model semantics:

```text
application use case
    │ GenerationRequest + CancellationToken
    ▼
ModelGateway
    │ typed GenerationEvent stream
    ▼
gateway implementation
    ├── ResourceAdmissionController
    └── ModelProvider port
             │
             ▼
      future Ollama adapter
```

`ModelGateway` is the public application-facing interface. `ModelProvider` is
the narrower infrastructure port implemented by provider adapters. The future
gateway implementation validates profile capabilities, acquires an admission
lease, invokes one provider, normalizes failures, and releases the lease on
completion, failure, disconnect, or cancellation.

### Requests

A generation request contains:

- a caller-generated UUID for correlation and idempotent observation;
- a configuration-owned profile identifier, never a provider model name;
- one or more immutable role/content messages;
- bounded input/output token limits;
- explicit sampling values;
- required capabilities.

Profiles use stable lowercase identifiers. Prompt and message content is
untrusted confidential data and is excluded from representations and errors.

### Capabilities

The initial capability vocabulary includes chat generation, streaming,
cancellation, deterministic seeding, structured output, embeddings, and
reranking. A `ModelDescriptor` reports the capabilities and token limits of one
configured profile without exposing provider-specific metadata.

Unsupported capabilities fail before provider invocation. Embedding, reranking,
and structured-output request shapes are added only with their first vertical
slices.

### Events and ordering

Provider output is normalized into:

1. exactly one `GenerationStarted`;
2. zero or more non-empty `TokenDelta` events;
3. exactly one terminal `GenerationCompleted` or `GenerationFailed`.

Every event carries the request UUID and a contiguous zero-based sequence.
`EventSequenceValidator` rejects request changes, gaps, duplicate starts,
events before start, events after terminal, and incomplete sequences. Transport
event IDs and replay persistence belong to the later streaming module.

Usage contains non-negative input/output token counts. Finish reasons are a
small stable enum. A failed event exposes only a normalized error code and its
fixed safe public message.

### Cancellation

A `CancellationSource` owns mutation and exposes a read-only
`CancellationToken`. Cancellation is sticky, idempotent, guarded against
competing requests, and records one normalized reason: user request, client
disconnect, deadline, service shutdown, or resource pressure.

Providers poll or await the token and must call `raise_if_cancelled` at bounded
points. Cancellation raises the normalized cancellation error; raw task or
provider exceptions do not cross the gateway boundary.

### Errors

`ModelGatewayError` exposes:

- a stable `ModelErrorCode`;
- a fixed safe public message;
- a retryability policy derived from the code.

It cannot accept an arbitrary provider message. Internal exceptions may be
chained for safe structured logging, but prompts, generated content, model
server responses, URLs, paths, and credentials are never public error fields.

### Resource admission

Every generation declares the interactive-generation workload and requests one
heavy slot. `ResourceAdmissionController.acquire` returns an async
`ResourceLease`. The caller must use it as an async context manager so capacity
is released on all exit paths.

The initial policy allows only one heavyweight local generation. Configuration
may later select profiles, but agents and requests cannot increase slot limits.

## Folder Structure

```text
packages/ai_engine/
├── pyproject.toml
└── src/aios_ai_engine/
    ├── __init__.py
    ├── cancellation.py
    ├── capabilities.py
    ├── errors.py
    ├── events.py
    ├── ports.py
    ├── requests.py
    └── resources.py
tests/unit/ai_engine/
├── test_cancellation.py
├── test_capabilities.py
├── test_errors.py
├── test_events.py
├── test_requests.py
└── test_resources.py
```

## Dependencies

`aios-ai-engine` requires Python 3.13 and depends only on the standard library.
It deliberately does not depend on FastAPI, Pydantic, HTTPX, Ollama, LangGraph,
SQLAlchemy, or the streaming transport module.

The package uses frozen dataclasses, enums, protocols, async iterators,
`asyncio.Event`, UUIDs, and bounded scalar validation.

## Implementation Plan

1. Create the independently buildable workspace package.
2. Define capability/profile value objects.
3. Define immutable message, sampling, limit, and generation requests.
4. Define safe normalized errors and retry policy.
5. Define ordered generation events and sequence validation.
6. Define cancellation source/token behavior.
7. Define admission request/lease/controller and model gateway/provider ports.
8. Export a deliberately small public surface.
9. Add boundary, validation, ordering, cancellation, and protocol tests.
10. Add the package to workspace quality, coverage, and architecture policy.

## Step-by-Step Tasks

1. Validate identifiers, text sizes, token bounds, and sampling ranges.
2. Ensure request/event objects are immutable and contain no provider types.
3. Test every allowed and rejected event transition.
4. Test cancellation idempotency, reason stability, waiting, and raising.
5. Test every error code's public message and retryability.
6. Test resource requests cannot ask for multiple heavy slots.
7. Use typed fakes in tests to prove the gateway and admission protocols are
   implementable without infrastructure.
8. Run focused tests followed by `make check`.

## Acceptance Criteria

- Application-facing contracts contain no Ollama-specific type or name.
- The package has no third-party runtime dependency.
- Requests are immutable, bounded, capability-explicit, and content-safe in
  representations.
- Events are typed, contiguous, request-scoped, and terminally complete.
- Public errors use fixed safe messages and stable retry policy.
- Cancellation is sticky, idempotent, awaitable, and reasoned.
- Admission requires one bounded heavyweight slot and an async lease.
- Gateway/provider protocols support streaming and cancellation.
- Architecture checks prevent inward dependencies on applications or
  infrastructure.
- Unit tests cover success and every validation/state/error boundary.

## Testing Strategy

Use deterministic unit tests only. No test opens a socket, starts a process,
loads a model, or relies on timing beyond an event-loop scheduling turn.
Protocol implementation tests use local typed fakes. Coverage remains at or
above the repository threshold and the full regression gate must pass.

The next task adds the deterministic streaming fake and reusable provider
conformance suite; it must implement these contracts without changing them
unless a documented defect is discovered.

## Future Improvements

- Structured JSON-schema request contracts
- Embedding and reranking request/result contracts
- Model profile compatibility/version negotiation
- Usage cost fields for explicitly approved remote providers
- Durable stream replay and transport event identifiers
- Adaptive admission based on measured memory pressure

## References

- [Provider-neutral model gateway ADR](../decisions/0003-provider-neutral-model-gateway.md)
- [System architecture](../architecture/SYSTEM_ARCHITECTURE.md)
- [Module boundaries](../architecture/MODULE_BOUNDARIES.md)
- [Resource budget](../operations/RESOURCE_BUDGET.md)
- [Threat model](../security/THREAT_MODEL.md)
- [Milestone 2 plan](../roadmap/MILESTONE_2_PLAN.md)
- [Engineering standards](../standards/ENGINEERING_STANDARDS.md)
