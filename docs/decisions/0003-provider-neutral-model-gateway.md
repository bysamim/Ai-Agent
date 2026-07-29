# ADR-0003: Put Ollama Behind a Provider-Neutral Model Gateway

- **Status:** Accepted
- **Date:** 2026-07-29
- **Owners:** AI-OS owner
- **Decision scope:** AI inference
- **Supersedes:** Not applicable

## Purpose

Use local Ollama/Qwen inference without coupling agents and workflows to a model
server, model identifier, or deployment location.

## Architecture

Application code requests typed capabilities: chat, structured generation,
embedding, and optional reranking. The gateway selects configured profiles and
normalizes streaming, cancellation, timeouts, errors, model metadata, and
telemetry.

## Decision

Ollama is the first inference adapter. Agents cannot import the Ollama client or
hardcode model names. Model output remains untrusted data.

## Consequences

- Local models can change without rewriting use cases
- Future remote providers implement the same contract
- Capability differences require explicit negotiation and tests
- The gateway becomes the enforcement point for resource admission

## Folder structure

Contracts live in `packages/ai_engine`; Ollama implementation lives in
`infrastructure/model_runtime`; configuration profiles live under `config`.

## Dependencies

Native Ollama, configurable Qwen-family models, typed HTTP client, streaming
engine, and resource scheduler.

## Implementation plan

Build deterministic fakes, define capability/error contracts, implement Ollama,
benchmark candidate profiles, and then connect streaming chat.

## Step-by-step tasks

1. Define request, event, and error models.
2. Add fake provider contract tests.
3. Add Ollama adapter.
4. Benchmark and approve model profiles.

## Acceptance criteria

- Application modules contain no Ollama-specific types.
- Cancellation and streaming are provider-independent.
- Models are configuration, not code constants.
- Default profiles meet measured M1 budgets.

## Testing strategy

Use contract tests across fake and Ollama adapters, structured-output cases,
failure injection, cancellation, and target-hardware benchmarks.

## Future improvements

Add remote GPU or cloud adapters with explicit privacy and authorization
policies.

## References

- [Resource budget](../operations/RESOURCE_BUDGET.md)
- [Threat model](../security/THREAT_MODEL.md)
