# V1 Chat Model Benchmark

## Result

`qwen3.5:4b` is accepted as the V1 balanced chat model with thinking disabled,
an 8,192-token context, one concurrent generation, and five-minute idle unload.

## Environment

- Date: 2026-07-30
- Hardware observed: MacBook Pro 18,3; Apple M1 Pro; 16 GB unified memory
- Operating system: macOS 26.5.2
- Ollama: 0.30.8
- Model digest:
  `2a654d98e6fba55d452b7043684e9b57a947e393bbffa62485a7aac05ee4eefd`
- Model: Qwen 3.5 4.7B, GGUF `Q4_K_M`
- Loaded allocation reported by Ollama: 3,357,959,781 bytes
- Local model storage: 3.2 GiB observed
- Settings: context 8,192; temperature 0; seed 42; thinking false

The hardware differs from the originally supplied MacBook Air M1 description.
The conservative 16 GB operating limits remain applicable, but performance
numbers in this report are specific to the observed M1 Pro.

## Method

One warm-up was excluded. Five fixed prompts then covered exact instruction,
arithmetic, summarization, structured output, and Hindi translation. Ollama's
non-streaming API duration and token counters were recorded. A separate
immediate loaded snapshot captured Ollama allocation and process RSS.

Raw JSONL results are intentionally ignored runtime evidence at
`.runtime/benchmarks/v1-chat-model.jsonl`; the reproducible script and summary
are committed.

## Results

| Metric | Result |
|---|---:|
| Successful requests | 5/5 |
| Median total response time | 1,113.9 ms |
| Observed range | 431.7–1,286.4 ms |
| Median generation rate | 34.0 tokens/s |
| Generation-rate range | 30.6–47.0 tokens/s |
| Instruction-quality checks | 4/5 strict |
| Loaded runner RSS | 4,079,744 KiB (3.89 GiB) |
| Ollama-reported model allocation | 3.13 GiB |
| Context length | 8,192 |

The exact text, arithmetic, summary, and translation cases passed. The
structured-output content was valid JSON but was wrapped in Markdown fences,
so it failed the strict “only JSON” instruction. Application structured output
must therefore use Ollama's schema/JSON formatting support rather than prompt
wording alone.

## Resource observations

The loaded runner stayed well below the 10 GB interactive AI-OS working-set
target. macOS swap was already high before the controlled measurement (5.7
GiB), later reached 11.9 GiB during a long-running development session, and
decreased to 11.3 GiB during the immediate loaded snapshot. This run does not
demonstrate swap growth caused by the model, but it also is not a clean
low-pressure baseline. Re-run an extended benchmark after a reboot or with
unrelated applications closed before raising context or concurrency.

No throttled VM pages were observed in the sampled `vm_stat` output. Interactive
responsiveness remained acceptable during the short prompts.

## Decision

Accept for V1:

- 4B provides useful sub-1.3-second short responses on the observed machine.
- Its roughly 4 GiB loaded process leaves headroom for the V1 services.
- 9B would consume substantially more of the shared 16 GB memory budget.
- Thinking stays off by default because it generated 165 tokens for a trivial
  exact-answer prompt and materially increased latency.

Constraints:

- Maximum one generation at a time.
- Default context remains 8K.
- Use native structured-output enforcement for JSON.
- Do not advertise the model's 256K maximum as an operational default.
- Keep larger models and thinking mode opt-in and unapproved for V1.

## Reproduction

```bash
make ollama-start
make benchmark-model
make ollama-stop
```

## References

- [Model selection](../../ai/V1_MODEL_SELECTION.md)
- [Ollama API usage metrics](https://docs.ollama.com/api/usage)
- [Ollama thinking capability](https://docs.ollama.com/capabilities/thinking)
- [Resource budget](../RESOURCE_BUDGET.md)
