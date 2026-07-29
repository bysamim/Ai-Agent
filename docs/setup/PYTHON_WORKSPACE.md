# Python Workspace

## Purpose

This document defines the first executable AI-OS workspace: uv-managed CPython,
the root dependency environment, the framework-free core package, and the
Python quality gate. It contains no API, database, AI, agent, or workflow code.

## Architecture

The repository uses one uv workspace and lockfile. The root project coordinates
development dependencies and consumes the API, worker, and core workspace
packages. `packages/core` publishes the framework-free `aios_core` module.

```text
root project (not packaged)
  ├── workspace dependency: aios-api
  ├── workspace dependency: aios-worker
  └── workspace dependency: aios-core
```

The project accepts CPython 3.13 patch releases but rejects other Python minor
versions. uv owns the virtual environment and interpreter discovery; macOS
Python remains untouched.

### Installed host tools

Installed on 2026-07-29:

- uv 0.12.0, Apple Silicon binary at `~/.local/bin/uv`
- uv-managed CPython 3.13.14

The official uv installer was downloaded over HTTPS and inspected before
execution. The installed executable reports `aarch64-apple-darwin`.

### Dependency model

- `pyproject.toml` declares compatible direct dependency ranges and tool
  configuration.
- `packages/core/pyproject.toml` owns core package metadata.
- `uv.lock` records exact production, workspace, build, and development
  resolutions.
- `.venv` is generated locally and ignored.
- `uv sync --locked --all-packages` refuses manifest/lock drift.
- Runtime libraries are added to their smallest owning workspace package.
- Quality tools remain in the root development dependency group.

### Quality tools

- Ruff formats, sorts imports, and runs selected correctness/modernization
  rules.
- mypy uses strict mode over production and test code.
- pytest uses strict configuration and markers.
- pytest-cov measures branch coverage across current production packages.
- The workspace enforces a 95% aggregate branch-coverage floor while critical
  boundary modules target complete branch coverage.

### Commands

```text
./scripts/check-python.sh
uv sync --locked --all-packages
uv run ruff format .
uv run ruff check --fix .
uv run mypy
uv run pytest
```

Only the first command represents the complete non-mutating gate. Formatter and
lint fix commands are explicit developer actions.

## Folder structure

```text
pyproject.toml
uv.lock
.python-version
packages/
└── core/
    ├── pyproject.toml
    └── src/
        └── aios_core/
            └── __init__.py
apps/
├── api/
└── worker/
scripts/
└── check-python.sh
tests/
└── unit/
    └── core/
        └── test_package.py
```

Future Python modules join the workspace only in their approved tasks.

## Dependencies

The root development group contains compatible ranges for Ruff, mypy, pytest,
and pytest-cov. The core package uses uv's build backend and has no runtime
dependencies. Exact resolved versions are authoritative in `uv.lock`.

## Implementation plan

1. Keep core framework-free and expose only deliberate public contracts.
2. Add API and worker as separate workspace packages in their owning tasks.
3. Add architecture-boundary checking when multiple product modules exist.
4. Wrap the Python gate in the root `make check` command later in Milestone 1.

## Step-by-step tasks

For each future Python dependency or package:

1. identify the owning module and reason for addition;
2. review support, license, resource, and security impact;
3. update the smallest manifest;
4. resolve and commit the lockfile;
5. add typed production behavior and tests;
6. run frozen sync and the complete Python gate.

## Acceptance criteria

- uv selects a managed Python 3.13 interpreter.
- The system Python installation is unchanged.
- Frozen workspace synchronization succeeds.
- `aios_core` installs and imports through workspace metadata.
- Formatting, lint, strict typing, tests, and branch coverage pass.
- The core package has no runtime framework dependency.
- Lockfile and manifests are committed together.

## Testing strategy

- Verify the managed interpreter reports Python 3.13.
- Run `uv lock --check` and frozen workspace sync.
- Run Ruff format/lint and strict mypy checks.
- Run deterministic pytest smoke tests with branch coverage.
- Inspect dependency trees for unexpected runtime packages.

## Future improvements

- Architecture/import boundary enforcement
- Package contract and property tests
- Dependency vulnerability and license scanning
- Cross-platform lock validation in CI

## References

- [Bootstrap specification](../bootstrap/BOOTSTRAP_SPECIFICATION.md)
- [uv project guide](https://docs.astral.sh/uv/guides/projects/)
- [uv workspaces](https://docs.astral.sh/uv/concepts/projects/workspaces/)
- [Ruff documentation](https://docs.astral.sh/ruff/)
- [mypy documentation](https://mypy.readthedocs.io/)
- [pytest documentation](https://docs.pytest.org/)
