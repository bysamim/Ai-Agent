#!/usr/bin/env bash

set -euo pipefail

script_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=scripts/ollama/common.sh
source "${script_dir}/common.sh"

if pid="$(ollama_pid)"; then
  version="$(curl --fail --silent --show-error "${ollama_url}/api/version")"
  printf 'Ollama is running on %s (PID %s): %s\n' \
    "${ollama_host}" "${pid}" "${version}"
  exit 0
fi

printf 'Ollama is stopped.\n'
exit 1
