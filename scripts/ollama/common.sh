#!/usr/bin/env bash

set -euo pipefail

ollama_scripts_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
repository_root="$(cd -- "${ollama_scripts_dir}/../.." && pwd)"
runtime_dir="${repository_root}/.runtime/ollama"
pid_file="${runtime_dir}/server.pid"
log_file="${runtime_dir}/server.log"
ollama_host="127.0.0.1:11434"
ollama_url="http://${ollama_host}"

ollama_pid() {
  [[ -f "${pid_file}" ]] || return 1
  local pid
  pid="$(tr -d '[:space:]' < "${pid_file}")"
  [[ "${pid}" =~ ^[0-9]+$ ]] || return 1
  kill -0 "${pid}" 2>/dev/null || return 1
  ps -p "${pid}" -o command= 2>/dev/null | grep -Fq 'ollama serve'
  printf '%s\n' "${pid}"
}

require_ollama() {
  if ! command -v ollama >/dev/null 2>&1; then
    printf 'Ollama is not installed. Follow docs/ai/OLLAMA_RUNTIME.md.\n' >&2
    exit 1
  fi
}
