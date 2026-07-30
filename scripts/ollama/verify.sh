#!/usr/bin/env bash

set -euo pipefail

script_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=scripts/ollama/common.sh
source "${script_dir}/common.sh"

require_ollama
expected_version="$(tr -d '[:space:]' < "${repository_root}/.ollama-version")"
actual_version="$(ollama --version 2>&1 | head -n 1)"

if [[ "${actual_version}" != *"${expected_version}"* ]]; then
  printf 'Expected Ollama %s, found: %s\n' \
    "${expected_version}" "${actual_version}" >&2
  exit 1
fi

pid="$(ollama_pid)" || {
  printf 'Ollama is not running through the project lifecycle scripts.\n' >&2
  exit 1
}

if ! lsof -nP -a -p "${pid}" -iTCP -sTCP:LISTEN |
  grep -Eq '127\.0\.0\.1:11434 \(LISTEN\)'; then
  printf 'Ollama is not listening only on expected loopback endpoint.\n' >&2
  exit 1
fi

version_json="$(curl --fail --silent --show-error "${ollama_url}/api/version")"
tags_json="$(curl --fail --silent --show-error "${ollama_url}/api/tags")"
printf 'Verified Ollama %s on loopback (PID %s).\n' \
  "${version_json}" "${pid}"
printf 'Installed models: %s\n' "${tags_json}"
