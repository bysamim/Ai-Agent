#!/usr/bin/env bash

set -euo pipefail

database_scripts_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
repository_root="$(cd -- "${database_scripts_dir}/../.." && pwd)"
compose_file="${repository_root}/deployment/database/compose.yaml"
secrets_dir="${repository_root}/storage/database/secrets"

compose() {
  docker compose --project-name aios --file "${compose_file}" "$@"
}

require_command() {
  local command_name="$1"
  if ! command -v "${command_name}" >/dev/null 2>&1; then
    printf 'ERROR Missing required command: %s\n' "${command_name}" >&2
    exit 1
  fi
}

require_runtime_tools() {
  require_command colima
  require_command docker
  docker compose version >/dev/null
}

require_secrets() {
  local secret_name
  for secret_name in admin_password app_password migrator_password; do
    local secret_path="${secrets_dir}/${secret_name}"
    if [[ ! -f "${secret_path}" ]]; then
      printf 'ERROR Missing database secret. Run ./scripts/database/configure.sh\n' >&2
      exit 1
    fi
    if [[ "$(stat -f '%Lp' "${secret_path}")" != "600" ]]; then
      printf 'ERROR Database secret permissions must be 600: %s\n' "${secret_name}" >&2
      exit 1
    fi
  done
}

ensure_runtime_started() {
  if ! colima status aios >/dev/null 2>&1; then
    colima start aios
  fi
  if [[ "$(docker context show)" != "colima-aios" ]]; then
    docker context use colima-aios >/dev/null
  fi
  docker info >/dev/null
}

wait_for_database() {
  local attempts=30
  local attempt
  for ((attempt = 1; attempt <= attempts; attempt += 1)); do
    if [[ "$(compose ps --format json database 2>/dev/null | tr -d '\n')" == *'"Health":"healthy"'* ]]; then
      return
    fi
    sleep 1
  done

  compose ps >&2
  printf 'ERROR Database did not become healthy within %d seconds.\n' "${attempts}" >&2
  exit 1
}
