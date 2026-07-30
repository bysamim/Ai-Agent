#!/usr/bin/env bash

set -euo pipefail

repository_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)"
compose_file="${repository_root}/deployment/database/compose.yaml"
init_file="${repository_root}/deployment/database/init/00-initialize.sh"
migration_file="${repository_root}/infrastructure/database/migrations/versions/0001_database_baseline.py"
conversation_migration="${repository_root}/infrastructure/database/migrations/versions/0002_conversations.py"

assert_contains() {
  local pattern="$1"
  local path="$2"
  if ! grep -Eq "${pattern}" "${path}"; then
    printf 'Missing expected pattern %s in %s\n' "${pattern}" "${path}" >&2
    exit 1
  fi
}

assert_contains 'pgvector/pgvector:0\.8\.2-pg17-bookworm@sha256:[a-f0-9]{64}' "${compose_file}"
assert_contains 'host_ip: 127\.0\.0\.1' "${compose_file}"
assert_contains 'internal: true' "${compose_file}"
assert_contains 'database_ingress:' "${compose_file}"
assert_contains 'POSTGRES_PASSWORD_FILE: /run/secrets/db_admin_password' "${compose_file}"
assert_contains 'password_encryption=scram-sha-256' "${compose_file}"
assert_contains 'pids_limit: 128' "${compose_file}"
assert_contains 'mem_limit: 768m' "${compose_file}"
assert_contains 'cpus: 1\.0' "${compose_file}"
assert_contains 'healthcheck:' "${compose_file}"
assert_contains 'CREATE EXTENSION IF NOT EXISTS vector' "${init_file}"
assert_contains 'NOBYPASSRLS' "${init_file}"
assert_contains 'REVOKE CREATE ON SCHEMA public FROM PUBLIC' "${init_file}"
assert_contains 'CREATE SCHEMA aios_system AUTHORIZATION aios_owner' "${migration_file}"
assert_contains 'DROP SCHEMA aios_system' "${migration_file}"
assert_contains 'ondelete="CASCADE"' "${conversation_migration}"
assert_contains 'ck_messages_position_non_negative' "${conversation_migration}"
assert_contains 'uq_messages_conversation_id' "${conversation_migration}"
assert_contains 'GRANT SELECT, INSERT, UPDATE, DELETE' "${conversation_migration}"
assert_contains 'op\.drop_table\("messages"' "${conversation_migration}"

if grep -Eqi '(password|secret)[[:space:]]*[:=][[:space:]]*["'\'']?[[:alnum:]]{16,}' \
  "${compose_file}" "${init_file}" "${conversation_migration}"; then
  printf 'Potential literal credential found in database configuration.\n' >&2
  exit 1
fi

bash -n \
  "${repository_root}"/deployment/database/init/00-initialize.sh \
  "${repository_root}"/scripts/database/*.sh \
  "${repository_root}"/scripts/check-database.sh

printf 'database configuration tests passed\n'
