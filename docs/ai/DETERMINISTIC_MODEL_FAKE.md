# Deterministic Model Fake and Provider Conformance

## Purpose

This document defines the reusable test implementation and conformance checks
for the provider-neutral model contracts. It lets application code exercise
streaming, completion, normalized failure, delay, cancellation, profile
discovery, and capability rejection without a model runtime, network, clock
delay, or nondeterministic generated text.

The fake is test support, not a production fallback. It must never silently
answer a real user request when a configured model provider is unavailable.

## Architecture

```text
test / application fixture
         │
         ▼
ScriptedModelProvider ──> FIFO GenerationScript
         │                    ├── EmitText
         │                    ├── Wait
         │                    ├── Complete
         │                    └── Fail
         ▼
normalized GenerationEvent stream

provider factory ──> reusable conformance scenarios
                         ├── profile discovery
                         ├── valid stream
                         ├── unknown profile
                         ├── capability rejection
                         └── pre-cancellation
```

`ScriptedModelProvider` implements the same `ModelProvider` port as the future
Ollama adapter. Configured model descriptors and scripts are copied into
immutable internal collections. Each profile consumes scripts in FIFO order,
which makes repeated calls explicit and prevents a test from accidentally
reusing a response.

### Script rules

A `GenerationScript` contains zero or more text/delay steps and exactly one
terminal step at the end:

- `EmitText` produces one non-empty `TokenDelta`;
- `Wait` invokes an injected async sleeper for a positive bounded duration;
- `Complete` produces token usage and a normalized finish reason;
- `Fail` produces one safe normalized `GenerationFailed`.

Text is excluded from object representations. Script validation rejects a
missing terminal step, multiple terminals, terminal steps before the end, empty
text, negative usage, unsafe delay values, and cancellation as a scripted
failure. Cancellation must travel through the cancellation token so adapters
prove cooperative behavior.

### Generation behavior

Before consuming a script, the fake:

1. rejects a cancelled request;
2. resolves the configuration-owned profile;
3. checks every required capability;
4. checks request limits against the descriptor;
5. requires deterministic-seed capability when a seed is present;
6. atomically consumes one script.

It then emits `GenerationStarted`, executes the script, and assigns contiguous
sequences. Cancellation is checked before every step and races an in-progress
delay. Cancelling during a wait cancels and drains the sleeper task before
raising the normalized cancellation error.

Queue exhaustion raises a safe provider-failure error. The fake records
accepted requests for test assertions; callers must treat that history as
confidential prompt data and never log it.

### Conformance suite

Reusable conformance helpers live under `tests/conformance/ai_engine`. They
accept only a provider factory and provider-neutral contracts. The factory
creates a fresh provider per scenario, allowing the current fake and future
mock-transport Ollama adapter to share the same behavioral assertions.

The baseline suite verifies:

- a known profile returns the expected descriptor;
- an unknown profile raises `PROFILE_NOT_FOUND`;
- a normal stream is contiguous, request-scoped, and terminal;
- missing capability fails before output;
- a pre-cancelled token raises `CANCELLED`.

Adapter-specific tests remain responsible for HTTP payload parsing, provider
error mapping, mid-stream cancellation, timeout mechanics, and transport
cleanup.

## Folder Structure

```text
packages/ai_engine/src/aios_ai_engine/
└── testing/
    ├── __init__.py
    └── scripted_provider.py
tests/
├── conformance/
│   └── ai_engine/
│       ├── __init__.py
│       └── provider.py
└── unit/ai_engine/
    ├── test_provider_conformance.py
    └── test_scripted_provider.py
```

## Dependencies

The implementation uses only Python 3.13 standard-library facilities already
available to `aios-ai-engine`: frozen dataclasses, enums, mapping proxies,
deques, async iterators, tasks, cancellation, and locks.

No runtime dependency, model package, model file, HTTP client, socket, process,
or wall-clock sleep is introduced. Production code does not import the testing
subpackage.

## Implementation Plan

1. Define immutable script steps and terminal validation.
2. Implement immutable profile/script configuration and FIFO consumption.
3. Validate profile capabilities and request limits before stream start.
4. Normalize generated sequences and terminal events.
5. Implement cancellation-aware injected delays with task cleanup.
6. Expose safe request history for explicit test inspection.
7. Build provider-neutral conformance helpers around a scenario factory.
8. Run the conformance suite against the scripted fake.
9. Add focused validation, sequencing, cancellation, failure, and concurrency
   tests.
10. Run `make check`.

## Step-by-Step Tasks

1. Test every script-step validation boundary.
2. Test scripts require exactly one final terminal step.
3. Test descriptors and scripts are isolated from caller mutation.
4. Test FIFO calls produce distinct deterministic streams.
5. Test missing profile, capability, seed capability, limits, and exhaustion.
6. Test immediate, between-step, and during-delay cancellation.
7. Test sleeper cancellation is drained without orphaned tasks.
8. Test simultaneous calls consume different scripts atomically.
9. Run the shared provider conformance scenarios.
10. Verify prompts and deltas remain absent from representations and errors.

## Acceptance Criteria

- The fake implements `ModelProvider` without adapter-specific types.
- Scripts are immutable, validated, FIFO, and deterministic.
- Every stream emitted by a valid script passes `EventSequenceValidator`.
- Delay tests require no real elapsed-time wait.
- Cancellation before and during generation raises normalized `CANCELLED`.
- Delay cancellation leaves no live helper task.
- Profile/capability/limit/seed failures occur before stream output.
- Queue exhaustion exposes no prompt, script text, or internal state.
- Concurrent calls atomically consume separate scripts.
- Conformance helpers can be reused by the future Ollama adapter.
- The package retains no third-party runtime dependencies.

## Testing Strategy

Tests use `asyncio.run` and injected controlled sleepers. They advance only
through explicit events, so they are deterministic on slow or loaded machines.
Concurrency tests synchronize tasks with events rather than timing guesses.

The conformance suite tests observable port behavior. Unit tests separately
cover fake-only scripting and cleanup behavior. Full repository coverage,
typing, architecture, builds, and frontend regression remain mandatory.

## Future Improvements

- Structured-output scripts after that request contract exists
- Embedding and reranking fake operations
- Token-accounting helpers derived from explicit fixtures
- Optional deterministic telemetry hooks
- Conformance scenarios for mid-stream transport failure and timeout
- Packaging test support separately if external consumers emerge

## References

- [Model gateway contracts](MODEL_GATEWAY_CONTRACTS.md)
- [Provider-neutral gateway ADR](../decisions/0003-provider-neutral-model-gateway.md)
- [Milestone 2 plan](../roadmap/MILESTONE_2_PLAN.md)
- [Engineering standards](../standards/ENGINEERING_STANDARDS.md)
