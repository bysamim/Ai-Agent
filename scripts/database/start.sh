#!/usr/bin/env bash

set -euo pipefail

database_scripts_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=scripts/database/common.sh
source "${database_scripts_dir}/common.sh"

require_runtime_tools
require_secrets
ensure_runtime_started

compose up --detach --wait --wait-timeout 60 database
printf 'Database is healthy on 127.0.0.1:%s.\n' "${AIOS_DATABASE_PORT:-5432}"
