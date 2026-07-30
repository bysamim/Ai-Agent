#!/usr/bin/env bash

set -euo pipefail

repository_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "${repository_root}"

[[ "$(tr -d '[:space:]' < .ollama-version)" == "0.30.8" ]]

for script in scripts/ollama/*.sh; do
  bash -n "${script}"
done

grep -Fq 'ollama_host="127.0.0.1:11434"' scripts/ollama/common.sh
grep -Fq "'ollama serve'" scripts/ollama/common.sh
grep -Fq 'kill -TERM "${pid}"' scripts/ollama/stop.sh

if grep -REn --include='*.sh' \
  'ollama[[:space:]]+(pull|run|create)|OLLAMA_HOST=.*0\.0\.0\.0' \
  scripts/ollama; then
  printf 'Ollama scripts download a model or expose the server.\n' >&2
  exit 1
fi

printf 'Ollama configuration tests passed\n'
