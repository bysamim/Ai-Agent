#!/usr/bin/env bash

set -euo pipefail

quality_scripts_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=scripts/quality/common.sh
source "${quality_scripts_dir}/common.sh"

printf '%s\n' \
  'AI-OS repository commands' \
  '' \
  '  make doctor            Read-only host prerequisite report' \
  '  make bootstrap         Install frozen project dependencies' \
  '  make format            Apply Python and frontend formatting' \
  '  make lint              Run Ruff and ESLint' \
  '  make typecheck         Run strict mypy and TypeScript' \
  '  make test-unit         Run fast Python/frontend unit tests' \
  '  make test-integration  Run non-database integration tests' \
  '  make test-database     Start/migrate/test PostgreSQL; preserve data' \
  '  make test-e2e          Report deferred browser-suite status' \
  '  make test              Run normal backend/frontend tests' \
  '  make build             Build Python packages and dashboard' \
  '  make policy            Run repository policy checks' \
  '  make check             Run the stateless CI-equivalent gate' \
  '  make services-up       Configure/start/migrate PostgreSQL' \
  '  make services-status   Inspect PostgreSQL state' \
  '  make services-down     Stop PostgreSQL; preserve its volume' \
  '  make ollama-start      Start Ollama on loopback' \
  '  make ollama-status     Inspect the project-managed Ollama server' \
  '  make ollama-stop       Stop the project-managed Ollama server' \
  '  make ollama-verify     Verify Ollama version, API, and binding' \
  '  make benchmark-model   Run the fixed V1 chat-model benchmark' \
  '' \
  'No Make target deletes volumes, credentials, caches, or user data.'
