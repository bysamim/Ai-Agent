#!/usr/bin/env bash

set -euo pipefail

benchmark_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
repository_root="$(cd -- "${benchmark_dir}/../.." && pwd)"
# shellcheck disable=SC1091
source "${repository_root}/config/models/v1-chat.env"

ollama_url="http://127.0.0.1:11434"
results_dir="${repository_root}/.runtime/benchmarks"
results_file="${results_dir}/v1-chat-model.jsonl"
mkdir -p "${results_dir}"
: >"${results_file}"

prompts=(
  "Reply with exactly: LOCAL_AI_READY"
  "A task takes 3 minutes and repeats 7 times. Give only the total minutes."
  "Summarize in one sentence: Local software keeps private data on the user's own computer and can continue working without a cloud connection."
  'Return only valid JSON with keys "name" and "enabled" for a feature named memory that is enabled.'
  "Translate 'Your files stay on this computer.' into Hindi. Return only the translation."
)

request() {
  local prompt="$1"
  jq -nc \
    --arg model "${AIOS_CHAT_MODEL}" \
    --arg prompt "${prompt}" \
    --arg keep_alive "${AIOS_CHAT_KEEP_ALIVE}" \
    --argjson num_ctx "${AIOS_CHAT_CONTEXT_TOKENS}" \
    --argjson think "${AIOS_CHAT_THINK}" \
    '{
      model: $model,
      prompt: $prompt,
      stream: false,
      think: $think,
      keep_alive: $keep_alive,
      options: {num_ctx: $num_ctx, temperature: 0, seed: 42}
    }' |
    curl --fail --silent --show-error \
      --header 'Content-Type: application/json' \
      --data-binary @- "${ollama_url}/api/generate"
}

printf 'Warming %s (excluded from results)...\n' "${AIOS_CHAT_MODEL}"
request "${prompts[0]}" >/dev/null

for index in "${!prompts[@]}"; do
  response="$(request "${prompts[$index]}")"
  jq -ce \
    --argjson run "$((index + 1))" \
    --arg prompt "${prompts[$index]}" \
    '{
      run: $run,
      prompt: $prompt,
      response: .response,
      done_reason: .done_reason,
      total_duration_ns: .total_duration,
      load_duration_ns: .load_duration,
      prompt_eval_count: .prompt_eval_count,
      prompt_eval_duration_ns: .prompt_eval_duration,
      eval_count: .eval_count,
      eval_duration_ns: .eval_duration
    }' <<<"${response}" | tee -a "${results_file}"
done

printf 'Raw benchmark results: %s\n' "${results_file}"
