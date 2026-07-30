# V1 Chat Model Selection

## Purpose

Select one useful local chat model that leaves enough memory and storage
headroom for the complete V1 application on a 16 GB M1 MacBook Air.

## Architecture

The application refers to the `balanced` model profile; infrastructure maps
that profile to the pinned Ollama model in `config/models/v1-chat.env`.
Application code does not contain a model tag.

```text
balanced profile -> Ollama adapter -> qwen3.5:4b
```

The initial operating context is capped at 8,192 tokens and only one generation
may run at a time. Thinking is disabled for responsive everyday chat, and the
model unloads after five idle minutes.

## Folder structure

- `config/models/v1-chat.env`: non-secret model identity and limits
- `scripts/benchmarks/model-chat.sh`: repeatable local benchmark
- `docs/operations/benchmarks/V1_CHAT_MODEL.md`: measured target-Mac results
- `.ollama-version`: runtime pin

## Dependencies

- Ollama `0.30.8`
- Qwen 3.5 model family
- `curl`, `jq`, `ps`, and standard macOS telemetry commands

## Implementation plan

Compare compact models, select one candidate, pull it once, record its immutable
digest and quantization, then run a warm-up plus five measured prompts.

## Candidate comparison

| Candidate | Ollama size | Decision |
|---|---:|---|
| `qwen3.5:2b` | 2.7 GB | Reject as default; quality compromise is too high |
| `qwen3.5:4b` | 3.4 GB | Select; balanced quality and local headroom |
| `qwen3.5:9b` | 6.6 GB | Defer; less V1 service and context headroom |
| `qwen3:8b` | 5.2 GB | Defer; older generation and larger footprint |

The model registry advertises a 256K maximum for Qwen 3.5, but V1 deliberately
uses 8K. Maximum supported context is not a safe default memory budget.

## Step-by-step tasks

1. Confirm at least 50 GB of free disk.
2. Pull only `qwen3.5:4b`.
3. Record the downloaded manifest digest, size, and quantization.
4. Warm the model once without including that request in results.
5. Run five fixed instruction, reasoning, summarization, structured-output, and
   multilingual prompts.
6. Record API timing counters, process memory, swap, disk, and failures.
7. Unload the model and stop Ollama.

## Acceptance criteria

- The selected model is stored locally and identified by digest.
- Five measured prompts complete without server errors.
- Median generation speed is recorded, not estimated.
- Model and runtime remain inside the 10 GB interactive working-set target.
- Swap and memory-pressure observations are recorded.
- Ollama is stopped after the benchmark.

## Testing strategy

Static tests validate the model configuration and ensure the benchmark uses
fixed prompts, one warm-up, five measurements, an 8K context, and no cloud
endpoint. The live benchmark is target-hardware evidence rather than a CI test.

## Future improvements

Evaluate a larger quality profile only after V1 is stable. Select a separate
embedding model during the RAG milestone rather than using the chat model.

## References

- [Qwen 3.5 in the Ollama registry](https://ollama.com/library/qwen3.5)
- [Qwen 3 in the Ollama registry](https://ollama.com/library/qwen3)
- [Local resource budget](../operations/RESOURCE_BUDGET.md)
