#!/usr/bin/env bash

set -euo pipefail

database_scripts_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=scripts/database/common.sh
source "${database_scripts_dir}/common.sh"

require_runtime_tools

if ! colima status aios >/dev/null 2>&1; then
  printf 'Colima profile aios is stopped.\n'
  exit 0
fi

if [[ "$(docker context show)" != "colima-aios" ]]; then
  printf 'Colima profile aios is running; Docker context is not active.\n'
  exit 0
fi

compose ps
