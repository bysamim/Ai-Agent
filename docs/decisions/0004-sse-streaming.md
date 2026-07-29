# ADR-0004: Use Typed Server-Sent Events for Initial Streaming

- **Status:** Accepted
- **Date:** 2026-07-29
- **Owners:** AI-OS owner
- **Decision scope:** Client run streaming
- **Supersedes:** Not applicable

## Purpose

Select a reliable transport for token deltas and workflow status without
premature bidirectional protocol complexity.

## Architecture

The streaming engine emits persisted, ordered typed events. FastAPI exposes
authorized SSE streams. The dashboard reconnects with the last event identifier
and deduplicates by run/sequence. Cancellation is a separate authenticated
command.

## Decision

Use SSE for initial chat and workflow output. Reserve WebSockets for later
bidirectional low-latency voice or live-stream sessions.

## Consequences

- Simple HTTP-compatible streaming and reconnection
- Events need stable schemas, sequence numbers, retention, and keepalives
- SSE is one-way, so commands remain ordinary HTTP operations
- Proxy buffering and connection limits must be tested

## Folder structure

Event contracts live in `packages/streaming`; persistence adapters in
`infrastructure/database`; API transport and dashboard client remain separate.

## Dependencies

FastAPI/ASGI streaming, PostgreSQL event records, typed TypeScript client, and
browser `EventSource`-compatible behavior or a fetch-based SSE client.

## Implementation plan

Define event schemas, implement persistence/replay, expose an authenticated
endpoint, add cancellation, and test reconnect behavior end to end.

## Step-by-step tasks

1. Define event envelope and sequence rules.
2. Implement in-memory contract tests.
3. Add durable event adapter and SSE endpoint.
4. Add dashboard client and reconnection tests.

## Acceptance criteria

- Events are ordered, typed, scoped, and replay-safe.
- Reconnection does not duplicate rendered output.
- Cancellation reaches the active provider/workflow.
- One user cannot subscribe to another run.

## Testing strategy

Test disconnect/reconnect, replay, duplicate delivery, slow clients, keepalive,
cancellation, failure, authorization, and proxy-compatible headers.

## Future improvements

Add WebSockets only for a measured bidirectional requirement and keep the same
canonical event types where possible.

## References

- [System architecture](../architecture/SYSTEM_ARCHITECTURE.md)
- [Network security](../security/NETWORK_SECURITY.md)
