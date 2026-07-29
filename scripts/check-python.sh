#!/usr/bin/env bash

set -euo pipefail

repository_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$repository_root"

uv sync --locked --all-packages
uv run ruff format --check .
uv run ruff check .
uv run mypy
uv run pytest
