#!/usr/bin/env bash

set -euo pipefail

repository_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${repository_root}"

./scripts/doctor.sh
uv sync --locked --all-packages
CI=true pnpm install --frozen-lockfile --reporter append-only

printf 'Bootstrap complete from committed lockfiles.\n'
