# Repository Bootstrap Specification

## Purpose

This specification defines the reproducible toolchain, dependency strategy,
workspace layout, developer commands, and validation gates that Milestone 1
will implement. It is documentation, not an instruction to install everything
at once.

Local inspection on 2026-07-29 found Apple Git 2.50.1 and macOS Python 3.9.6.
Homebrew, uv, Node.js, pnpm, Docker, and Ollama were not installed. The system
Python must remain untouched.

## Architecture

### Selected toolchain

| Concern | Selection | Version policy |
|---|---|---|
| macOS packages | Homebrew | Current stable formula metadata at install time |
| Python runtime | CPython 3.13 managed by uv | Pin minor in `.python-version`; lock exact dependencies |
| Python projects | uv workspace | Commit `pyproject.toml` and `uv.lock` |
| Node.js runtime | Node.js 24 LTS | Pin major/minor policy in `.node-version` |
| JavaScript packages | pnpm 10 workspace | Pin exact pnpm in root `package.json` |
| Backend API | FastAPI/Pydantic | Compatible versions locked by uv |
| Persistence | SQLAlchemy/Alembic | Compatible versions locked by uv |
| Workflows | LangGraph | Added only with its first vertical slice |
| Frontend | Next.js/React/TypeScript | Versions locked by pnpm |
| Python format/lint | Ruff | Locked development dependency |
| Python typing | mypy strict baseline | Locked development dependency |
| Python tests | pytest | Locked development dependency |
| Frontend lint | ESLint | Locked development dependency |
| Frontend format | Prettier | Locked development dependency |
| Frontend unit tests | Vitest and Testing Library | Locked development dependencies |
| Browser tests | Playwright | Locked; browser downloaded in explicit task |
| Infrastructure | Docker Compose v2 | PostgreSQL/pgvector only at first |
| Local inference | Native Ollama | Installed and benchmarked separately |
| Command entry point | Makefile with thin scripts | No business logic in Make targets |

Python 3.13 is selected instead of the macOS 3.9 runtime or newest 3.14 line:
it is supported by uv while retaining compatibility margin for AI/document
libraries. Node 24 is LTS; Node 26 remains Current until October 2026. Exact
patch versions are resolved and recorded during bootstrap, not guessed here.

### Workspace model

The root coordinates two independently locked ecosystems:

```text
.
├── apps/
│   ├── api/                     # Python FastAPI deployable
│   ├── dashboard/               # Next.js deployable
│   └── worker/                  # Python background process
├── packages/                    # Python domain/application packages
├── infrastructure/             # Python adapters and operational assets
├── tests/                       # Cross-module Python/system tests
├── package.json                 # pnpm workspace scripts and version pin
├── pnpm-workspace.yaml
├── pnpm-lock.yaml
├── pyproject.toml               # uv workspace and Python tool configuration
├── uv.lock
├── .python-version
├── .node-version
├── Makefile
└── .env.example
```

The dashboard owns its `package.json`. Python packages use one uv workspace and
one lockfile until independent release requirements justify separation.

### Dependency policy

- Direct dependencies declare compatible ranges; lockfiles record exact
  transitive resolutions.
- `uv.lock` and `pnpm-lock.yaml` are committed and never hand-edited.
- Frozen install checks fail when manifests and locks disagree.
- Production, development, and optional dependency groups remain separate.
- LangGraph, Playwright, parsers, OCR, voice, and media packages are added only
  when their module is implemented.
- Dependency updates are intentional, review release notes, and run the full
  relevant gate.
- Git, URL, wildcard, and unpinned container dependencies require an ADR.
- PostgreSQL/pgvector and other container images use immutable version tags and
  later digest pinning for release profiles.

### Configuration bootstrap

The first service task creates `.env.example` containing safe placeholders
only. Runtime `.env` remains ignored. Settings use the `AIOS_` prefix and fail
before accepting work when required values are missing.

### Canonical developer commands

The Makefile will expose stable orchestration names:

| Command | Purpose |
|---|---|
| `make bootstrap` | Verify prerequisites and install locked project dependencies |
| `make format` | Apply Python and frontend formatters |
| `make lint` | Run Ruff and ESLint without mutation |
| `make typecheck` | Run mypy and TypeScript checking |
| `make test-unit` | Run fast backend/frontend unit suites |
| `make test-integration` | Run non-database integration and contract tests |
| `make test-database` | Start, migrate, and validate real PostgreSQL |
| `make test-e2e` | Report deferred Playwright work until its owning task |
| `make test` | Run the normal local test gate |
| `make build` | Build Python distributions and the production dashboard |
| `make policy` | Run lock, documentation, secret, architecture, and API checks |
| `make check` | Run the complete stateless CI-equivalent gate |
| `make services-up` | Start only declared local infrastructure |
| `make services-status` | Inspect local infrastructure state |
| `make services-down` | Stop project infrastructure without deleting volumes |
| `make doctor` | Report safe versions, connectivity, and resource readiness |

Make targets delegate to version-controlled scripts or package commands. They
must be non-destructive, idempotent where practical, and work from repository
root.

### CI-equivalent gate

`make check` becomes the mandatory pre-commit/pull-request gate:

1. verify lockfiles are current and installs are frozen;
2. check formatting;
3. run Python and frontend lint;
4. run mypy and TypeScript strict checks;
5. run deterministic unit tests;
6. enforce architecture/import boundaries;
7. validate documentation links and generated API drift;
8. scan tracked files for secrets;
9. build the dashboard and Python packages when they exist.

Integration, end-to-end, security, migration, and benchmark suites run through
separate explicit targets and are added to the required gate when risk demands.

### Installation order

1. Configure repository Git identity.
2. Install Homebrew only after confirming its official installer and target.
3. Install uv and use it to provision CPython 3.13.
4. Install Node 24 LTS and pin pnpm 10.
5. Bootstrap locked Python and frontend skeletons.
6. Install a container runtime and validate Docker Compose.
7. Start PostgreSQL/pgvector with project-scoped volumes.
8. Install Ollama natively only before the model-gateway milestone.

No installer is piped into a shell without user approval and source
verification. Each external installation is its own task when it changes the
host.

## Folder structure

Bootstrap creates only directories required by the active vertical slice.
Empty module scaffolding is avoided. Documentation remains under `docs`;
repeatable checks live in `scripts`; deployable entry points live in `apps`.

## Dependencies

Base prerequisites are Xcode Command Line Tools, Git, Homebrew, uv, CPython
3.13, Node 24 LTS, pnpm 10, and a Docker-compatible Compose runtime.
PostgreSQL/pgvector and Ollama are introduced in later Milestone 1/2 tasks.

## Implementation plan

1. Configure Git identity and create version pins.
2. Create the Python workspace and quality tooling.
3. Create the Next.js workspace and quality tooling.
4. Add stable Makefile commands and diagnostic scripts.
5. Add PostgreSQL/pgvector Compose infrastructure and migrations.
6. Run clean bootstrap and CI-equivalent validation.

## Step-by-step tasks

Each bootstrap task must inventory prerequisites, request permission for host
changes, create only its scoped files, lock dependencies, add smoke tests,
document exact commands, run from a clean checkout state where feasible, and
record installed versions in `Task.md`.

## Acceptance criteria

- System Python and macOS-managed files are not modified.
- Python and Node versions are explicitly pinned.
- Lockfiles reproduce all project dependencies.
- One root command performs the normal local quality gate.
- Host installations and large downloads require explicit approval.
- Optional AI/browser/document dependencies are not installed prematurely.
- A clean checkout can follow documented commands without hidden global state.

## Testing strategy

- Test prerequisite detection on missing and installed states.
- Verify frozen installs against lockfiles.
- Run all command targets from repository root.
- Test failure messages for missing configuration and services.
- Recreate application environments without deleting durable user data.
- Compare local and future CI command behavior.

## Future improvements

- Signed dependency attestations and software bills of materials
- Automated dependency update pull requests
- Reproducible container image builds
- Additional hardware and operating-system profiles

## References

- [uv project guide](https://docs.astral.sh/uv/guides/projects/)
- [uv Python versions](https://docs.astral.sh/uv/concepts/python-versions/)
- [Node.js releases](https://nodejs.org/en/about/previous-releases)
- [Next.js installation requirements](https://nextjs.org/docs/app/getting-started/installation)
- [Ruff formatter](https://docs.astral.sh/ruff/formatter/)
- [mypy strict mode](https://mypy.readthedocs.io/en/stable/getting_started.html)
- [pytest documentation](https://docs.pytest.org/en/stable/)
