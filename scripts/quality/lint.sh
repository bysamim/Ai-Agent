#!/usr/bin/env bash

set -euo pipefail

quality_scripts_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=scripts/quality/common.sh
source "${quality_scripts_dir}/common.sh"

uv run ruff format --check .
uv run ruff check .
pnpm format:check
pnpm lint
