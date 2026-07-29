#!/usr/bin/env bash

set -euo pipefail

export CI=true
export NEXT_TELEMETRY_DISABLED=1

pnpm install --frozen-lockfile --reporter append-only
pnpm format:check
pnpm lint
pnpm typecheck
pnpm test:coverage
pnpm build
pnpm audit --prod --audit-level high
