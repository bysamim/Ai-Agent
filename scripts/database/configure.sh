#!/usr/bin/env bash

set -euo pipefail

database_scripts_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
repository_root="$(cd -- "${database_scripts_dir}/../.." && pwd)"
secrets_dir="${repository_root}/storage/database/secrets"

umask 077
mkdir -p "${secrets_dir}"

created=0
for secret_name in admin_password app_password migrator_password; do
  secret_path="${secrets_dir}/${secret_name}"
  if [[ ! -e "${secret_path}" ]]; then
    openssl rand -hex 32 > "${secret_path}"
    created=$((created + 1))
  fi
  chmod 600 "${secret_path}"
done

printf 'Database credentials ready (%d created, values not displayed).\n' "${created}"
