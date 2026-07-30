#!/usr/bin/env bash

set -euo pipefail

quality_scripts_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=scripts/quality/common.sh
source "${quality_scripts_dir}/common.sh"

uv lock --check
uv run python -m scripts.quality.check_repository
uv run python -m scripts.quality.export_openapi --check
./tests/database/configuration_test.sh
./tests/ai/model_configuration_test.sh
./tests/ollama/configuration_test.sh
./tests/scripts/quality_commands_test.sh
