#!/usr/bin/env bash

set -euo pipefail

quality_scripts_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=scripts/quality/common.sh
source "${quality_scripts_dir}/common.sh"

./scripts/quality/policy.sh
./scripts/check-python.sh
uv build --all-packages
./scripts/check-frontend.sh
