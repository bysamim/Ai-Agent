#!/usr/bin/env bash

set -euo pipefail

database_scripts_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=scripts/database/common.sh
source "${database_scripts_dir}/common.sh"

require_runtime_tools
require_secrets
ensure_runtime_started
wait_for_database

export AIOS_DATABASE_HOST="127.0.0.1"
export AIOS_DATABASE_PORT="${AIOS_DATABASE_PORT:-5432}"
export AIOS_DATABASE_NAME="aios"
export AIOS_DATABASE_USERNAME="aios_migrator"
export AIOS_DATABASE_PASSWORD_FILE="${secrets_dir}/migrator_password"

cd "${repository_root}"
uv run alembic --config infrastructure/database/alembic.ini "$@"
