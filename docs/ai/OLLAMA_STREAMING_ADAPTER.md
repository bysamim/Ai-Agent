# Ollama Streaming Adapter

## Purpose

Connect the provider-neutral AI engine to the local Ollama API without exposing
Ollama payloads, model tags, transport errors, or generated text in public
errors and logs.

## Architecture

```text
GenerationRequest -> ModelProvider port -> OllamaModelProvider -> HTTPX
                                                      |
                                             127.0.0.1:11434
```

`aios-ai-engine` remains dependency-free. The adapter and HTTP client live in
the independently buildable `aios-model-runtime` infrastructure package.
Configuration maps the stable `balanced` profile to the pinned V1 model.

## Folder structure

```text
infrastructure/model_runtime/
├── pyproject.toml
└── src/aios_model_runtime/
    ├── __init__.py
    ├── config.py
    └── ollama.py
tests/unit/model_runtime/
tests/integration/model_runtime/
```

## Dependencies

- `aios-ai-engine`
- HTTPX 0.28
- Ollama 0.30.8 local API
- Pinned `qwen3.5:4b` model

No FastAPI, database, dashboard, LangGraph, or cloud dependency belongs here.

## Implementation plan

1. Define validated immutable Ollama profile and endpoint configuration.
2. Map provider-neutral messages and sampling controls to `/api/chat`.
3. Parse Ollama NDJSON into normalized start, delta, completion, and failure
   events.
4. Race every blocked stream read against cooperative cancellation.
5. Enforce a whole-request deadline and close transport resources on exit.
6. Normalize HTTP, timeout, protocol, capacity, and connection failures.
7. Add mock-transport conformance and adapter-specific tests.
8. Add an opt-in live smoke test that is excluded from normal CI.

## Step-by-step tasks

1. Reject non-loopback endpoints, mutable/invalid configuration, unknown
   profiles, unsupported capabilities, and unsafe token limits.
2. Ensure request payloads include the pinned tag, 8K context, non-thinking
   mode, output bound, sampling values, and no cloud URL.
3. Ignore empty content chunks and require one valid terminal chunk.
4. Map `stop` and `length`; reject unknown terminal reasons safely.
5. Validate returned usage against caller limits.
6. Test connection, HTTP, malformed JSON, provider error, timeout, and
   mid-stream cancellation behavior.
7. Prove response streams and cancellation helper tasks are closed.

## Acceptance criteria

- The adapter implements `ModelProvider` and passes shared conformance.
- Domain code imports no HTTPX or Ollama types.
- Every successful stream is contiguous and terminal.
- Cancellation interrupts a blocked read and raises normalized `CANCELLED`.
- Timeout and provider errors disclose no prompt or raw response.
- The normal test suite opens no real socket.
- The live smoke test is explicit and local-only.

## Testing strategy

Use HTTPX `MockTransport` and controlled async byte streams for deterministic
unit tests. Run shared provider conformance against a fresh mock adapter. The
opt-in live test requires `AIOS_RUN_LIVE_MODEL_TESTS=1`, an already-running
loopback Ollama server, and the pinned model; it never downloads a model.

## Future improvements

Add structured JSON-schema requests, health/readiness model verification,
telemetry hooks, embeddings, and configurable thinking after their V1 tasks.

## References

- [Ollama chat API](https://docs.ollama.com/api/chat)
- [Ollama streaming](https://docs.ollama.com/api/streaming)
- [Ollama error handling](https://docs.ollama.com/api/errors)
- [Model gateway contracts](MODEL_GATEWAY_CONTRACTS.md)
- [V1 model selection](V1_MODEL_SELECTION.md)
