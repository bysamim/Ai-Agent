#!/usr/bin/env bash

set -euo pipefail

repository_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "${repository_root}"

required_targets=(
  help
  doctor
  bootstrap
  format
  lint
  typecheck
  test-unit
  test-integration
  test-database
  test-e2e
  test
  build
  policy
  check
  services-up
  services-status
  services-down
  ollama-start
  ollama-status
  ollama-stop
  ollama-verify
  benchmark-model
)

for script in scripts/bootstrap.sh scripts/quality/*.sh scripts/ollama/*.sh; do
  bash -n "${script}"
done

for target in "${required_targets[@]}"; do
  if ! grep -Eq "^${target}:" Makefile; then
    printf 'missing required Make target: %s\n' "${target}" >&2
    exit 1
  fi
done

if grep -REn --include='*.sh' --include='Makefile' \
  'docker compose .*down.*(--volumes|-v)|rm[[:space:]]+-[A-Za-z]*r' \
  Makefile scripts/quality scripts/bootstrap.sh; then
  printf 'quality commands contain a destructive operation\n' >&2
  exit 1
fi

printf 'quality command configuration tests passed\n'
