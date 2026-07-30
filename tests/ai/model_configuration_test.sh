#!/usr/bin/env bash

set -euo pipefail

repository_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "${repository_root}"

# shellcheck disable=SC1091
source config/models/v1-chat.env

[[ "${AIOS_CHAT_MODEL}" == "qwen3.5:4b" ]]
[[ "${AIOS_CHAT_CONTEXT_TOKENS}" == "8192" ]]
[[ "${AIOS_CHAT_KEEP_ALIVE}" == "5m" ]]
[[ "${AIOS_CHAT_MAX_CONCURRENCY}" == "1" ]]
[[ "${AIOS_CHAT_THINK}" == "false" ]]
[[ "${AIOS_CHAT_MODEL_DIGEST}" =~ ^[0-9a-f]{64}$ ]]

bash -n scripts/benchmarks/model-chat.sh
[[ "$(grep -c '^  "' scripts/benchmarks/model-chat.sh)" -eq 5 ]]
grep -Fq 'Warming' scripts/benchmarks/model-chat.sh
grep -Fq '127.0.0.1:11434' scripts/benchmarks/model-chat.sh

if grep -E 'https?://[^"]+' scripts/benchmarks/model-chat.sh |
  grep -Fv 'http://127.0.0.1:11434'; then
  printf 'Model benchmark contains a non-local endpoint.\n' >&2
  exit 1
fi

printf 'V1 chat model configuration tests passed\n'
