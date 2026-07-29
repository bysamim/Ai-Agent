# ADR-0005: Use uv and pnpm with Committed Lockfiles

- **Status:** Accepted
- **Date:** 2026-07-29
- **Owners:** AI-OS owner
- **Decision scope:** Development toolchain
- **Supersedes:** Not applicable

## Purpose

Select a fast, reproducible Python/TypeScript toolchain that does not modify the
macOS system Python and exposes one stable local quality interface.

## Architecture

Use uv-managed CPython 3.13 and one uv workspace/lockfile for backend packages.
Use Node 24 LTS and a pnpm 10 workspace/lockfile for the dashboard. A root
Makefile delegates to locked tools.

## Decision

Pin runtime policies in `.python-version`, `.node-version`, and the
`packageManager` field. Commit `uv.lock` and `pnpm-lock.yaml`. Use Ruff, mypy,
pytest, ESLint, Prettier, Vitest, and Playwright as scoped locked dependencies.

## Consequences

- System Python remains untouched
- Frozen installs are reproducible and drift-detectable
- Two ecosystems retain appropriate native tooling
- uv and pnpm become bootstrap prerequisites

## Folder structure

Root manifests coordinate workspaces; deployables retain package-specific
configuration only where necessary; scripts and Make targets remain thin.

## Dependencies

uv, CPython 3.13, Node 24 LTS, pnpm 10, and the locked quality tools.

## Implementation plan

Add version files and manifests, bootstrap minimal skeletons, generate locks,
then implement `make check` and prerequisite diagnostics.

## Step-by-step tasks

1. Configure Git identity and version pins.
2. Bootstrap Python workspace.
3. Bootstrap pnpm/Next.js workspace.
4. Add root commands and frozen-install checks.

## Acceptance criteria

- Clean setup never writes into system Python.
- Manifests and lockfiles cannot drift undetected.
- Strict typing and deterministic tests are mandatory.
- One documented command runs the standard local gate.

## Testing strategy

Recreate environments from lockfiles, run frozen installs, test missing-tool
diagnostics, and execute the same commands locally and in CI.

## Future improvements

Add dependency attestations, automated updates, and release SBOM generation.

## References

- [Bootstrap specification](../bootstrap/BOOTSTRAP_SPECIFICATION.md)
- [uv projects](https://docs.astral.sh/uv/guides/projects/)
- [Node.js releases](https://nodejs.org/en/about/previous-releases)
