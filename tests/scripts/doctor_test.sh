#!/usr/bin/env bash

set -euo pipefail

repository_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
doctor="${repository_root}/scripts/doctor.sh"

if [[ ! -x "$doctor" ]]; then
  printf 'doctor script is not executable: %s\n' "$doctor" >&2
  exit 1
fi

repository_output="$(
  cd "$repository_root"
  AIOS_DOCTOR_PROFILE=repository "$doctor"
)"

grep -Fq 'PASS  .python-version: 3.13' <<<"$repository_output"
grep -Fq 'PASS  .node-version: 24' <<<"$repository_output"
grep -Fq 'PASS  .ollama-version: 0.30.8' <<<"$repository_output"
grep -Fq 'READY Repository prerequisites are valid.' <<<"$repository_output"

set +e
bootstrap_output="$(
  cd "$repository_root"
  AIOS_DOCTOR_PROFILE=bootstrap "$doctor" 2>&1
)"
bootstrap_status=$?
set -e

if [[ "$bootstrap_status" -eq 0 ]]; then
  grep -Fq 'READY Bootstrap prerequisites are valid.' <<<"$bootstrap_output"
else
  grep -Fq 'NOT READY' <<<"$bootstrap_output"
  grep -Fq 'No changes were made.' <<<"$bootstrap_output"
fi

set +e
unknown_output="$(
  cd "$repository_root"
  AIOS_DOCTOR_PROFILE=unknown "$doctor" 2>&1
)"
unknown_status=$?
set -e

if [[ "$unknown_status" -eq 0 ]]; then
  printf 'unknown profile unexpectedly passed\n' >&2
  exit 1
fi

grep -Fq 'FAIL  Unknown profile: unknown' <<<"$unknown_output"

printf 'doctor tests passed\n'
