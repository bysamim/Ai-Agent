#!/usr/bin/env bash

set -euo pipefail

script_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=scripts/ollama/common.sh
source "${script_dir}/common.sh"

require_ollama
mkdir -p "${runtime_dir}"

if pid="$(ollama_pid)"; then
  printf 'Ollama is already running (PID %s).\n' "${pid}"
  exit 0
fi

rm -f "${pid_file}"
OLLAMA_HOST="${ollama_host}" nohup ollama serve >"${log_file}" 2>&1 &
pid=$!
printf '%s\n' "${pid}" >"${pid_file}"

for _ in {1..40}; do
  if curl --fail --silent --show-error "${ollama_url}/api/version" >/dev/null 2>&1; then
    printf 'Ollama started on %s (PID %s).\n' "${ollama_host}" "${pid}"
    exit 0
  fi
  if ! kill -0 "${pid}" 2>/dev/null; then
    printf 'Ollama exited during startup. See %s.\n' "${log_file}" >&2
    rm -f "${pid_file}"
    exit 1
  fi
  sleep 0.25
done

printf 'Ollama did not become ready. See %s.\n' "${log_file}" >&2
exit 1
