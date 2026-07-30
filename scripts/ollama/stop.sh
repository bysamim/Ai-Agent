#!/usr/bin/env bash

set -euo pipefail

script_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=scripts/ollama/common.sh
source "${script_dir}/common.sh"

if ! pid="$(ollama_pid)"; then
  rm -f "${pid_file}"
  printf 'Ollama is already stopped.\n'
  exit 0
fi

kill -TERM "${pid}"
for _ in {1..40}; do
  if ! kill -0 "${pid}" 2>/dev/null; then
    rm -f "${pid_file}"
    printf 'Ollama stopped.\n'
    exit 0
  fi
  sleep 0.25
done

printf 'Ollama did not stop after SIGTERM (PID %s).\n' "${pid}" >&2
exit 1
