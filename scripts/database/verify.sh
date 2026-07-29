#!/usr/bin/env bash

set -euo pipefail

database_scripts_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=scripts/database/common.sh
source "${database_scripts_dir}/common.sh"

require_runtime_tools
require_secrets
ensure_runtime_started
wait_for_database

admin_psql() {
  compose exec --no-TTY database \
    psql --set=ON_ERROR_STOP=1 --username aios_admin --dbname aios "$@"
}

app_psql() {
  compose exec --no-TTY database sh -ceu \
    'PGPASSWORD="$(cat /run/secrets/db_app_password)" exec psql --set=ON_ERROR_STOP=1 --host 127.0.0.1 --username aios_app --dbname aios "$@"' \
    sh "$@"
}

migrator_psql() {
  compose exec --no-TTY database sh -ceu \
    'PGPASSWORD="$(cat /run/secrets/db_migrator_password)" exec psql --set=ON_ERROR_STOP=1 --host 127.0.0.1 --username aios_migrator --dbname aios "$@"' \
    sh "$@"
}

[[ "$(admin_psql --tuples-only --no-align --command 'SHOW server_version;' | cut -d. -f1)" == "17" ]]
[[ "$(admin_psql --tuples-only --no-align --command "SELECT extversion FROM pg_extension WHERE extname = 'vector';")" == "0.8.2" ]]
[[ "$(admin_psql --tuples-only --no-align --command 'SHOW password_encryption;')" == "scram-sha-256" ]]
[[ "$(admin_psql --tuples-only --no-align --command "SELECT '[1,2,3]'::vector <-> '[4,5,6]'::vector;")" == "5.196152422706632" ]]

role_policy="$(
  admin_psql --tuples-only --no-align --field-separator='|' --command \
    "SELECT rolname, rolsuper, rolcreatedb, rolcreaterole, rolreplication, rolbypassrls, rolconnlimit FROM pg_roles WHERE rolname IN ('aios_app', 'aios_migrator', 'aios_owner') ORDER BY rolname;"
)"
[[ "${role_policy}" == *"aios_app|f|f|f|f|f|20"* ]]
[[ "${role_policy}" == *"aios_migrator|f|f|f|f|f|3"* ]]
[[ "${role_policy}" == *"aios_owner|f|f|f|f|f|-1"* ]]

membership="$(
  admin_psql --tuples-only --no-align --command \
    "SELECT pg_has_role('aios_migrator', 'aios_owner', 'MEMBER') AND NOT pg_has_role('aios_app', 'aios_owner', 'MEMBER');"
)"
[[ "${membership}" == "t" ]]

if app_psql --command 'CREATE TABLE app_must_not_create (id integer);' >/dev/null 2>&1; then
  printf 'ERROR Application role unexpectedly created a table.\n' >&2
  exit 1
fi

migrator_psql --command \
  "SET ROLE aios_owner; CREATE TABLE IF NOT EXISTS foundation_persistence_check (marker text PRIMARY KEY); GRANT SELECT, INSERT, UPDATE, DELETE ON foundation_persistence_check TO aios_app;" \
  >/dev/null
app_psql --command \
  "INSERT INTO foundation_persistence_check (marker) VALUES ('survives-restart') ON CONFLICT (marker) DO NOTHING;" \
  >/dev/null

compose restart database >/dev/null
wait_for_database

[[ "$(app_psql --tuples-only --no-align --command "SELECT marker FROM foundation_persistence_check WHERE marker = 'survives-restart';")" == "survives-restart" ]]
migrator_psql --command \
  'SET ROLE aios_owner; DROP TABLE foundation_persistence_check;' \
  >/dev/null

hba_file="$(admin_psql --tuples-only --no-align --command 'SHOW hba_file;')"
compose exec --no-TTY database sh -ceu \
  'grep -Eq "^[[:space:]]*host[[:space:]]+all[[:space:]]+all[[:space:]]+all[[:space:]]+scram-sha-256" "$1"' \
  sh "${hba_file}"

container_id="$(compose ps --quiet database)"
[[ "$(docker inspect --format '{{.State.Health.Status}}' "${container_id}")" == "healthy" ]]
[[ "$(docker inspect --format '{{.HostConfig.Memory}} {{.HostConfig.NanoCpus}} {{.HostConfig.PidsLimit}} {{.Platform}}' "${container_id}")" == "805306368 1000000000 128 linux" ]]
[[ "$(docker inspect --format '{{(index (index .NetworkSettings.Ports "5432/tcp") 0).HostIp}}:{{(index (index .NetworkSettings.Ports "5432/tcp") 0).HostPort}}' "${container_id}")" == "127.0.0.1:${AIOS_DATABASE_PORT:-5432}" ]]
bash -c "</dev/tcp/127.0.0.1/${AIOS_DATABASE_PORT:-5432}"

printf 'Database verification passed (PostgreSQL 17, pgvector 0.8.2, roles, SCRAM, vector SQL, persistence, loopback, limits).\n'
