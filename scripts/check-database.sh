#!/usr/bin/env bash

set -euo pipefail

./tests/database/configuration_test.sh
./scripts/database/verify.sh
./scripts/database/check-persistence.sh
