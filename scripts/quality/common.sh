#!/usr/bin/env bash

set -euo pipefail

quality_scripts_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
repository_root="$(cd -- "${quality_scripts_dir}/../.." && pwd)"

cd "${repository_root}"
