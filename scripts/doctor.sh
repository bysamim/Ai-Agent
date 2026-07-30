#!/usr/bin/env bash

set -uo pipefail

profile="${AIOS_DOCTOR_PROFILE:-bootstrap}"
failures=0

pass() {
  printf 'PASS  %s\n' "$1"
}

warn() {
  printf 'WARN  %s\n' "$1"
}

fail() {
  printf 'FAIL  %s\n' "$1"
  failures=$((failures + 1))
}

version_line() {
  "$@" 2>&1 | head -n 1
}

require_command() {
  local command_name="$1"
  local label="$2"

  if command -v "$command_name" >/dev/null 2>&1; then
    pass "${label}: $(version_line "$command_name" --version)"
  else
    fail "${label}: not installed"
  fi
}

require_version_text() {
  local command_name="$1"
  local expected="$2"
  local label="$3"
  local output

  if ! command -v "$command_name" >/dev/null 2>&1; then
    fail "${label}: not installed (expected ${expected})"
    return
  fi

  output="$("$command_name" --version 2>&1)"
  if [[ "$output" == *"${expected}"* ]]; then
    pass "${label}: ${expected}"
  else
    fail "${label}: unexpected version output (expected ${expected})"
  fi
}

require_major_version() {
  local command_name="$1"
  local expected_major="$2"
  local label="$3"
  local raw_version
  local normalized_version
  local actual_major

  if ! command -v "$command_name" >/dev/null 2>&1; then
    fail "${label}: not installed (expected major ${expected_major})"
    return
  fi

  raw_version="$(version_line "$command_name" --version)"
  normalized_version="${raw_version#v}"
  actual_major="${normalized_version%%.*}"

  if [[ "$actual_major" == "$expected_major" ]]; then
    pass "${label}: ${raw_version}"
  else
    fail "${label}: ${raw_version} (expected major ${expected_major})"
  fi
}

require_docker_compose() {
  if ! command -v docker >/dev/null 2>&1; then
    fail "Docker Compose: cannot inspect without Docker CLI"
    return
  fi

  local raw_version
  if raw_version="$(docker compose version 2>/dev/null)"; then
    pass "Docker Compose: ${raw_version}"
  else
    fail "Docker Compose: plugin not installed"
  fi
}

require_uv_python() {
  local expected_minor="$1"
  local python_path
  local raw_version

  if ! command -v uv >/dev/null 2>&1; then
    fail "Python: cannot inspect managed Python ${expected_minor} without uv"
    return
  fi

  if ! python_path="$(uv python find "$expected_minor" 2>/dev/null)"; then
    fail "Python: uv-managed Python ${expected_minor} is not installed"
    return
  fi

  raw_version="$(version_line "$python_path" --version)"
  if [[ "$raw_version" == "Python ${expected_minor}."* ]]; then
    pass "Python: ${raw_version} (${python_path})"
  else
    fail "Python: ${raw_version} (expected ${expected_minor}.x)"
  fi
}

check_pin() {
  local path="$1"
  local expected="$2"

  if [[ ! -f "$path" ]]; then
    fail "${path}: missing"
    return
  fi

  local value
  value="$(tr -d '[:space:]' < "$path")"
  if [[ "$value" == "$expected" ]]; then
    pass "${path}: ${value}"
  else
    fail "${path}: ${value:-empty} (expected ${expected})"
  fi
}

printf 'AI-OS prerequisite doctor\n'
printf 'Profile: %s\n' "$profile"
printf 'Architecture: %s\n' "$(uname -m)"

if [[ "$(uname -s)" == "Darwin" ]]; then
  pass "Operating system: macOS"
else
  fail "Operating system: expected macOS, found $(uname -s)"
fi

require_command git "Git"
check_pin ".python-version" "3.13"
check_pin ".node-version" "24"
check_pin ".ollama-version" "0.30.8"

if [[ "$profile" == "repository" ]]; then
  if [[ "$failures" -eq 0 ]]; then
    printf 'READY Repository prerequisites are valid.\n'
    exit 0
  fi

  printf 'NOT READY %d repository prerequisite(s) failed.\n' "$failures"
  exit 1
fi

if [[ "$profile" != "bootstrap" ]]; then
  fail "Unknown profile: ${profile}"
else
  if command -v brew >/dev/null 2>&1; then
    pass "Homebrew: $(version_line brew --version)"
  else
    warn "Homebrew: optional and not installed"
  fi
  require_command uv "uv"
  require_uv_python "3.13"
  require_major_version node 24 "Node.js"
  require_major_version pnpm 10 "pnpm"
  require_command docker "Docker"
  require_docker_compose
  require_command colima "Colima"

  require_version_text ollama "0.30.8" "Ollama"
fi

if [[ "$failures" -eq 0 ]]; then
  printf 'READY Bootstrap prerequisites are valid.\n'
  exit 0
fi

printf 'NOT READY %d bootstrap prerequisite(s) failed.\n' "$failures"
printf 'No changes were made. Follow docs/setup/PREREQUISITES.md one task at a time.\n'
exit 1
