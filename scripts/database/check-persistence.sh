#!/usr/bin/env bash

set -euo pipefail

database_scripts_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=scripts/database/common.sh
source "${database_scripts_dir}/common.sh"

"${database_scripts_dir}/start.sh"
"${database_scripts_dir}/migrate.sh" upgrade head

integration_table="aios_system.integration_transaction_check"

run_migrator_sql() {
  compose exec --no-TTY database sh -ceu \
    'PGPASSWORD="$(cat /run/secrets/db_migrator_password)" exec psql --set=ON_ERROR_STOP=1 --host 127.0.0.1 --username aios_migrator --dbname aios --command "$1"' \
    sh "$1"
}

cleanup() {
  run_migrator_sql \
    "SET ROLE aios_owner; DROP TABLE IF EXISTS ${integration_table};" \
    >/dev/null
}
trap cleanup EXIT

run_migrator_sql \
  "SET ROLE aios_owner; CREATE TABLE ${integration_table} (marker text PRIMARY KEY); GRANT SELECT, INSERT, UPDATE, DELETE ON ${integration_table} TO aios_app;" \
  >/dev/null

export AIOS_RUN_DATABASE_TESTS=1
export AIOS_DATABASE_HOST="127.0.0.1"
export AIOS_DATABASE_PORT="${AIOS_DATABASE_PORT:-5432}"
export AIOS_DATABASE_NAME="aios"
export AIOS_DATABASE_USERNAME="aios_app"
export AIOS_DATABASE_PASSWORD_FILE="${secrets_dir}/app_password"

cd "${repository_root}"
uv run pytest --no-cov -m database tests/integration/database
