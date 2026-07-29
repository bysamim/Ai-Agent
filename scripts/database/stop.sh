#!/usr/bin/env bash

set -euo pipefail

database_scripts_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=scripts/database/common.sh
source "${database_scripts_dir}/common.sh"

require_runtime_tools

if ! colima status aios >/dev/null 2>&1; then
  printf 'Database runtime is already stopped.\n'
  exit 0
fi

if [[ "$(docker context show)" != "colima-aios" ]]; then
  docker context use colima-aios >/dev/null
fi

compose stop --timeout 30 database
printf 'Database stopped; named volume preserved.\n'
