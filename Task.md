# Task Tracker

## Milestone 0 — Architecture and Engineering Foundation

### Task M0-S1-T1 — Product and architecture blueprint

**Status:** Complete

**Objective:** Define the product boundary, target architecture, module
ownership, technology decisions, engineering standards, and delivery roadmap
before introducing runtime code.

**Files created:**

- `docs/product/PRODUCT_REQUIREMENTS.md`
- `docs/architecture/SYSTEM_ARCHITECTURE.md`
- `docs/architecture/MODULE_BOUNDARIES.md`
- `docs/architecture/TECHNOLOGY_DECISIONS.md`
- `docs/standards/ENGINEERING_STANDARDS.md`
- `docs/roadmap/MASTER_ROADMAP.md`

**Files modified:**

- `.gitignore`
- `README.md`
- `Task.md`

**Implementation summary:**

1. Defined functional and non-functional product requirements.
2. Designed a modular-monolith architecture with explicit ports and adapters.
3. Assigned ownership and dependency rules to every requested AI-OS module.
4. Recorded hardware-aware technology and operating decisions.
5. Established coding, testing, security, observability, and Git standards.
6. Broke delivery into milestones, sprints, and session-sized tasks.

**Acceptance criteria:**

- [x] The product scope and exclusions are explicit.
- [x] Every requested module has a boundary and dependency rule.
- [x] Local and future cloud deployment use the same core interfaces.
- [x] M1/16 GB constraints are addressed.
- [x] Security, testing, logging, and failure handling standards are defined.
- [x] The roadmap is incremental and requires milestone approval.
- [x] Application code and runtime dependencies were not introduced.

**Documentation validation:**

- Markdown files are present and non-empty.
- Relative documentation links resolve to files in the repository.
- Requested sections appear in the core product and architecture documents.
- Terminology is aligned around domain, application, port, and adapter layers.

**Suggested commit:**

```text
docs: establish AI-OS product and architecture blueprint
```

### Task M0-S2-T1 — Repository governance and decision records

**Status:** Complete

**Objective:** Establish safe repository conventions, decision-record templates,
configuration and secret-handling rules, Definition of Done, and review quality
gates before application bootstrap.

**Files created:**

- `.editorconfig`
- `CONTRIBUTING.md`
- `.github/pull_request_template.md`
- `docs/standards/GIT_WORKFLOW.md`
- `docs/standards/CONFIGURATION_AND_SECRETS.md`
- `docs/standards/DEFINITION_OF_DONE.md`
- `docs/templates/ADR_TEMPLATE.md`
- `docs/templates/RFC_TEMPLATE.md`

**Files modified:**

- `README.md`
- `Task.md`

**Implementation summary:**

1. Standardized text encoding, line endings, indentation, and final newlines.
2. Defined branch, commit, pull-request, release, and emergency Git policies.
3. Defined typed configuration precedence, names, redaction, rotation, and
   future secret-manager boundaries.
4. Added reusable ADR and RFC templates with security and M1 resource sections.
5. Added a complete Definition of Done and pull-request validation checklist.
6. Documented the contribution workflow and deliberate Git identity setup.

**Acceptance criteria:**

- [x] Git is initialized and `main` tracks the private `origin`.
- [x] Secrets and private runtime data are excluded by policy and `.gitignore`.
- [x] Repository formatting conventions are editor-independent.
- [x] ADR and RFC templates capture tradeoffs, security, data, testing, resource
      impact, and rollback.
- [x] Configuration is classified, typed, validated, redacted, and replaceable.
- [x] Commit and pull-request quality gates are explicit.
- [x] Definition of Done covers implementation, data, security, tests,
      operations, documentation, and delivery.
- [x] No application code or runtime dependency was introduced.

**Validation:**

- All repository Markdown links resolve.
- All policy and template files are present and non-empty.
- `.gitignore` continues to cover secret, database, model, document, browser,
  log, cache, and build outputs.
- EditorConfig declares a root configuration with Python and Markdown rules.
- The working tree contained no unrelated changes before this task.

**Commit message:**

```text
docs: define repository governance and decision process
```

### Task M0-S3-T1 — Local operating constraints and security foundation

**Status:** Complete

**Objective:** Establish measurable operating guardrails and security/data
policies before executable services or autonomous capabilities are introduced.

**Files created:**

- `docs/operations/RESOURCE_BUDGET.md`
- `docs/security/THREAT_MODEL.md`
- `docs/security/NETWORK_SECURITY.md`
- `docs/data/DATA_LIFECYCLE.md`

**Files modified:**

- `README.md`
- `Task.md`

**Implementation summary:**

1. Defined provisional memory, concurrency, disk, model-profile, and context
   budgets for the M1/16 GB target.
2. Defined a reproducible benchmark protocol without claiming unmeasured
   performance.
3. Modeled assets, trust boundaries, threat actors, security invariants, and
   principal mitigations.
4. Established R0–R4 capability risk levels with action-bound approval rules.
5. Defined loopback-only services, trust zones, CSRF/CORS/session controls,
   container boundaries, and deny-by-default browser egress.
6. Defined data classification, provenance, retention, export, deletion,
   encrypted backup, restore validation, and initial RPO/RTO targets.
7. Anchored runtime-data ignore rules to the repository root so documentation
   and future source packages with names such as `data` remain trackable.

**Acceptance criteria:**

- [x] Hardware guardrails distinguish provisional limits from benchmark facts.
- [x] Heavy AI, embedding, OCR, browser, and future voice work has bounded
      concurrency.
- [x] Agents cannot change resource or security policy.
- [x] Every future tool operation maps to a capability risk level.
- [x] Model output and retrieved content are explicitly untrusted.
- [x] R3 actions require exact just-in-time approval and R4 is denied by
      default.
- [x] Services bind to loopback and browser tools cannot reach private services
      by default.
- [x] Data and derivatives have classification, retention, export, and deletion
      rules.
- [x] Backups require encryption, failure-domain separation, and tested restore.
- [x] No application code, dependency, or fabricated benchmark result was
      introduced.

**Validation:**

- All repository Markdown links resolve.
- New policy files are present, non-empty, and contain every required document
  section.
- Risk levels, data classes, trust zones, and resource limits are internally
  consistent across the four policies.
- Root runtime data remains ignored while `docs/data/` is trackable.
- Repository secret-pattern and whitespace checks pass.

**Commit message:**

```text
docs: define local security data and resource policies
```

### Task M0-S4-T1 — Bootstrap specification and Milestone 0 exit review

**Status:** Complete

**Objective:** Select the reproducible development toolchain, formalize accepted
architecture decisions, specify bootstrap/quality behavior, and prove readiness
to request the Milestone 0 exit decision.

**Files created:**

- `docs/bootstrap/BOOTSTRAP_SPECIFICATION.md`
- `docs/decisions/0001-modular-monolith.md`
- `docs/decisions/0002-postgresql-pgvector.md`
- `docs/decisions/0003-provider-neutral-model-gateway.md`
- `docs/decisions/0004-sse-streaming.md`
- `docs/decisions/0005-reproducible-toolchain.md`
- `docs/roadmap/MILESTONE_1_PLAN.md`
- `docs/roadmap/MILESTONE_0_EXIT_REVIEW.md`

**Files modified:**

- `README.md`
- `Task.md`

**Implementation summary:**

1. Audited installed tools without modifying the Mac.
2. Selected uv-managed CPython 3.13, Node 24 LTS, pnpm 10, locked dependencies,
   Ruff, mypy, pytest, ESLint, Prettier, Vitest, and Playwright.
3. Specified workspace manifests, install order, stable Make commands, frozen
   dependencies, and the CI-equivalent gate.
4. Recorded accepted ADRs for modular deployment, PostgreSQL/pgvector, the model
   gateway, SSE, and the reproducible toolchain.
5. Broke Milestone 1 into eleven session-sized tasks across five sprints.
6. Completed the Milestone 0 exit checklist, leaving only owner approval open.

**Local tool audit:**

- Git: Apple Git 2.50.1
- Python: macOS Python 3.9.6; not suitable as the project runtime
- Homebrew: not installed
- uv: not installed
- Node.js/Corepack/pnpm: not installed
- Docker: not installed
- Ollama: not installed

**Acceptance criteria:**

- [x] System Python is explicitly protected from project modification.
- [x] Runtime and package management policies are selected.
- [x] Exact dependency resolutions will be committed in lockfiles.
- [x] Optional AI/browser/document dependencies are deferred to owning tasks.
- [x] One stable local quality command and its checks are specified.
- [x] Foundational architecture decisions are recorded.
- [x] Milestone 1 work is session-sized and host changes remain approval-bound.
- [x] No dependency or runtime code was introduced.

**Validation:**

- Primary upstream documentation supports the selected version policies.
- All repository Markdown links resolve.
- New design files contain all required document sections.
- ADR identifiers are unique and ordered.
- Whitespace and repository secret-pattern checks pass.

**Commit message:**

```text
docs: complete platform bootstrap specification
```

### Milestone 0 exit decision

Milestone 0 is complete. The owner approved the transition to Milestone 1.

## Milestone 1 — Repository and Core Platform

### Task M1-S1-T1 — Git identity and prerequisite doctor

**Status:** Complete

**Objective:** Establish verified repository-local commit identity, runtime
version policies, and a non-mutating prerequisite diagnostic before installing
host or project dependencies.

**Files created:**

- `.python-version`
- `.node-version`
- `scripts/doctor.sh`
- `tests/scripts/doctor_test.sh`
- `docs/setup/PREREQUISITES.md`

**Files modified:**

- `README.md`
- `Task.md`
- `docs/roadmap/MILESTONE_0_EXIT_REVIEW.md`

**Repository configuration:**

- Git name: `Samim Hoque`
- Git email: `219878537+BySamim@users.noreply.github.com`
- Scope: this repository only

**Implementation summary:**

1. Verified GitHub public identity metadata and configured an ID-based no-reply
   author identity without changing global Git settings.
2. Pinned Python 3.13 and Node 24 runtime policies.
3. Added a read-only doctor with repository and bootstrap profiles.
4. Added tests for repository readiness, current bootstrap state, and invalid
   profile handling.
5. Documented current tool inventory, phased installation, approval, rollback,
   and system-Python protection.
6. Recorded owner approval and closed Milestone 0.

**Acceptance criteria:**

- [x] Git identity is deliberate, private, and repository-scoped.
- [x] Python and Node runtime policies are committed.
- [x] The doctor makes no host or repository changes.
- [x] Repository-only readiness passes without external packages.
- [x] Missing bootstrap dependencies produce actionable failure.
- [x] Doctor tests cover success, current host state, and invalid input.
- [x] System Python remains untouched.
- [x] No package or host dependency was installed.

**Validation:**

- `AIOS_DOCTOR_PROFILE=repository ./scripts/doctor.sh`
- `./tests/scripts/doctor_test.sh`
- `bash -n scripts/doctor.sh tests/scripts/doctor_test.sh`
- Documentation link, required-section, whitespace, and secret-pattern checks
- Git configuration verification

**Commit message:**

```text
chore: define local development prerequisites
```

### Task M1-S1-T2 — Locked Python workspace

**Status:** Complete

**Objective:** Install an isolated Python toolchain and establish a reproducible,
strictly typed, tested workspace without modifying macOS Python or introducing
application frameworks.

**Files created:**

- `pyproject.toml`
- `uv.lock`
- `packages/core/pyproject.toml`
- `packages/core/src/aios_core/__init__.py`
- `tests/unit/core/test_package.py`
- `scripts/check-python.sh`
- `docs/setup/PYTHON_WORKSPACE.md`

**Files modified:**

- `.gitignore`
- `README.md`
- `Task.md`
- `docs/setup/PREREQUISITES.md`
- `scripts/doctor.sh`

**Host changes:**

- Installed uv 0.12.0 to `~/.local/bin`.
- Installed uv-managed CPython 3.13.14.
- Created the ignored repository-local `.venv`.
- macOS `/usr/bin/python3` remains Python 3.9.6 and was not modified.

**Implementation summary:**

1. Downloaded and inspected uv's official HTTPS installer before execution.
2. Verified the installed uv executable is native Apple Silicon.
3. Provisioned CPython 3.13.14 through uv.
4. Created one uv workspace with a framework-free `aios-core` member.
5. Locked Ruff, mypy, pytest, pytest-cov, build, and transitive dependencies.
6. Configured Ruff formatting/linting, strict mypy, strict pytest, branch
   coverage, and an initial 100% package-boundary threshold.
7. Added a complete non-mutating Python check script and smoke test.
8. Updated the doctor to inspect uv-managed Python and treat Homebrew as
   optional.

**Acceptance criteria:**

- [x] uv and managed CPython are native Apple Silicon installations.
- [x] Python 3.13 is selected from `.python-version`.
- [x] System Python remains unchanged.
- [x] Frozen synchronization succeeds from `uv.lock`.
- [x] The core package installs and imports through workspace metadata.
- [x] Ruff format and lint pass.
- [x] Strict mypy passes.
- [x] pytest passes with 100% branch coverage for the initial package.
- [x] The core package has no runtime framework dependency.
- [x] FastAPI, database, AI, agent, and workflow dependencies were not added.

**Validation:**

- `uv lock --check`
- `uv sync --locked --all-packages`
- `./scripts/check-python.sh`
- `./tests/scripts/doctor_test.sh`
- Managed Python: 3.13.14
- System Python: 3.9.6
- 1 unit test passed; 100% branch coverage
- Ruff: 31 files formatted and lint-clean
- mypy: 2 source files checked with no issues

**Commit message:**

```text
build: bootstrap locked Python workspace
```

### Task M1-S2-T1 — FastAPI health foundation

**Status:** Complete

**Objective:** Establish the production API boundary with safe local settings,
explicit composition, health semantics, request correlation, structured public
errors, and a tested OpenAPI contract.

**Files created:**

- `.env.example`
- `apps/api/pyproject.toml`
- `apps/api/src/aios_api/__init__.py`
- `apps/api/src/aios_api/application/__init__.py`
- `apps/api/src/aios_api/application/health.py`
- `apps/api/src/aios_api/config.py`
- `apps/api/src/aios_api/errors.py`
- `apps/api/src/aios_api/main.py`
- `apps/api/src/aios_api/middleware/__init__.py`
- `apps/api/src/aios_api/middleware/correlation.py`
- `apps/api/src/aios_api/models.py`
- `apps/api/src/aios_api/routes/__init__.py`
- `apps/api/src/aios_api/routes/health.py`
- `docs/backend/API_FOUNDATION.md`
- `tests/contract/api/test_openapi.py`
- `tests/integration/api/test_health.py`
- `tests/unit/api/test_config.py`
- `tests/unit/api/test_correlation.py`
- `tests/unit/api/test_health_service.py`
- `tests/unit/api/test_main.py`

**Files modified:**

- `README.md`
- `Task.md`
- `docs/setup/PYTHON_WORKSPACE.md`
- `pyproject.toml`
- `uv.lock`

**Locked runtime dependencies:**

- FastAPI 0.141.1
- Pydantic 2.13.4
- Pydantic Settings 2.14.2
- Starlette 1.3.1
- Uvicorn 0.52.0
- HTTPX 0.28.1 as a development-only ASGI test client

**Implementation summary:**

1. Added a separately packaged `aios-api` workspace deployable.
2. Added immutable `AIOS_` settings with loopback-only host validation and safe
   diagnostic summaries.
3. Added framework-independent readiness protocols, aggregation, and exception
   containment.
4. Added UUID correlation middleware with validation, response propagation,
   request state, context isolation, and safe fallback behavior.
5. Standardized application, validation, HTTP, and unexpected errors into one
   public envelope.
6. Added cheap liveness and dependency-aware readiness endpoints under
   `/api/v1`.
7. Added explicit OpenAPI metadata, operation identifiers, success models, and
   readiness failure schema.
8. Replaced deprecated framework test-client usage with HTTPX direct ASGI
   transport.

**Acceptance criteria:**

- [x] Application construction opens no connection and starts no server.
- [x] Settings are typed, immutable, environment-prefixed, and loopback-safe.
- [x] Routes contain transport mapping rather than infrastructure health logic.
- [x] Correlation values are canonical UUIDs and propagate through errors and
      response headers.
- [x] 404, 422, application, structured HTTP, and unexpected failures use safe
      public error envelopes.
- [x] Liveness is dependency-free and readiness returns 503 on required failure.
- [x] OpenAPI documents the versioned health contracts.
- [x] FastAPI dependencies are isolated to the API package.
- [x] No database, AI, agent, memory, or workflow dependency was introduced.

**Validation:**

- `uv lock --check`
- `uv sync --locked --all-packages`
- `./scripts/check-python.sh`
- Ruff: 49 files formatting-clean and lint-clean
- mypy: 19 source files checked with no issues
- pytest: 33 tests passed
- Coverage: 100% statements and branches across `aios_api` and `aios_core`
- OpenAPI contract test passed
- Real Uvicorn loopback smoke test returned HTTP 200 with a correlation header
- Clean Uvicorn startup and graceful shutdown confirmed

**Commit message:**

```text
feat(api): establish typed service foundation
```

### Task M1-S2-T2 — Worker process foundation

**Status:** Complete

**Objective:** Establish a standalone worker process with deterministic
lifecycle, injected component boundaries, readiness, cooperative signals,
cancellation-safe cleanup, and safe execution context.

**Files created:**

- `apps/worker/pyproject.toml`
- `apps/worker/src/aios_worker/__init__.py`
- `apps/worker/src/aios_worker/config.py`
- `apps/worker/src/aios_worker/context.py`
- `apps/worker/src/aios_worker/lifecycle.py`
- `apps/worker/src/aios_worker/main.py`
- `apps/worker/src/aios_worker/runtime.py`
- `apps/worker/src/aios_worker/shutdown.py`
- `docs/backend/WORKER_FOUNDATION.md`
- `tests/integration/worker/test_runtime.py`
- `tests/unit/worker/test_config.py`
- `tests/unit/worker/test_context.py`
- `tests/unit/worker/test_lifecycle.py`
- `tests/unit/worker/test_main.py`
- `tests/unit/worker/test_shutdown.py`
- Python package markers under `tests/`

**Files modified:**

- `.env.example`
- `README.md`
- `Task.md`
- `docs/setup/PYTHON_WORKSPACE.md`
- `pyproject.toml`
- `uv.lock`

**Implementation summary:**

1. Added a separately packaged `aios-worker` deployable with no new third-party
   runtime dependency beyond the existing settings stack.
2. Added immutable worker settings with bounded per-component cleanup timeout.
3. Added immutable UUID/UTC execution context with allowlisted log metadata.
4. Added an enforced lifecycle state machine with immutable history.
5. Added idempotent shutdown signaling that preserves the first reason.
6. Added component startup in declaration order and cleanup in reverse order.
7. Ensured cleanup continues across adapter failures and reports only safe
   component names.
8. Added cancellation cleanup and chained cleanup failures without hiding the
   original cancellation cause.
9. Added temporary SIGINT/SIGTERM handlers that are removed after worker exit.

**Acceptance criteria:**

- [x] Import and construction create no task, connection, or signal handler.
- [x] Settings are typed, immutable, prefixed, and bounded.
- [x] Readiness is true only after every component starts and before shutdown.
- [x] Components start in order and started components stop in reverse order.
- [x] Cleanup continues after failure and enforces component timeouts.
- [x] Shutdown is idempotent and preserves the first reason.
- [x] Cancellation performs cleanup and propagates correct cancellation state.
- [x] Context contains canonical UUID, UTC time, version, environment, and no
      sensitive data.
- [x] SIGINT and SIGTERM produce graceful worker exit.
- [x] No database, durable job, LangGraph, model, agent, or browser dependency
      was introduced.

**Validation:**

- `uv lock --check`
- `uv sync --locked --all-packages`
- `./scripts/check-python.sh`
- Ruff: 73 files formatting-clean and lint-clean
- mypy: 42 source files checked with no issues
- pytest: 59 tests passed
- Coverage: 100% statements and branches across API, worker, and core
- Real CLI SIGINT smoke test exited cleanly
- Controlled subprocess SIGTERM smoke test exited with status 0

**Commit message:**

```text
feat(worker): establish background process foundation
```

### Task M1-S3-T1 — Node/pnpm and Next.js workspace

**Status:** Complete

**Objective:** Install the approved native frontend runtime and establish a
locked, strictly typed, tested Next.js App Router workspace.

**Files created:**

- `package.json`
- `pnpm-workspace.yaml`
- `pnpm-lock.yaml`
- `apps/dashboard/package.json`
- `apps/dashboard/next.config.ts`
- `apps/dashboard/postcss.config.mjs`
- `apps/dashboard/eslint.config.mjs`
- `apps/dashboard/prettier.config.mjs`
- `apps/dashboard/.prettierignore`
- `apps/dashboard/tsconfig.json`
- `apps/dashboard/vitest.config.ts`
- `apps/dashboard/src/app/globals.css`
- `apps/dashboard/src/app/layout.tsx`
- `apps/dashboard/src/app/page.tsx`
- `apps/dashboard/src/app/page.test.tsx`
- `apps/dashboard/src/test/setup.ts`
- `docs/frontend/DASHBOARD_WORKSPACE.md`
- `scripts/check-frontend.sh`

**Files modified:**

- `.gitignore`
- `README.md`
- `Task.md`
- `docs/setup/PREREQUISITES.md`

**Host changes:**

- Installed official Node.js 24.18.1 for macOS arm64 under
  `~/.local/node-v24.18.1` after SHA-256 verification.
- Added user-local executable links without modifying macOS system runtimes.
- Activated pnpm 10.34.5 through Node's bundled Corepack.
- Installed an ignored 540 MB repository-local frontend dependency tree.

**Implementation summary:**

1. Verified the official Apple Silicon Node archive against Node.js's published
   checksum manifest.
2. Pinned Node 24 and exact pnpm 10.34.5 toolchain policies.
3. Added a two-package pnpm workspace with a committed frozen lockfile.
4. Added Next.js 16 App Router, React 19, and Tailwind CSS 4.
5. Enforced strict TypeScript, Next.js Core Web Vitals linting, and Prettier.
6. Added Vitest, Testing Library, jsdom, and 95% global coverage thresholds.
7. Added a minimal semantic dashboard page and behavior-focused smoke test.
8. Added a single frontend quality script and complete setup/rollback docs.
9. Added a 24-hour dependency maturity window and explicit native build-script
   policy.
10. Overrode vulnerable framework transitive dependencies with patched PostCSS
    and Sharp releases and added a production advisory gate.

**Acceptance criteria:**

- [x] Node.js is version 24.18.1 and native arm64.
- [x] pnpm is exactly 10.34.5 and selected by the repository manifest.
- [x] Frozen dependency installation succeeds from `pnpm-lock.yaml`.
- [x] Dashboard uses Next.js App Router and React Server Components by default.
- [x] Strict TypeScript, ESLint, Prettier, and Tailwind CSS are configured.
- [x] Vitest and Testing Library execute an accessible component smoke test.
- [x] Coverage meets the configured 95% thresholds.
- [x] The optimized production build succeeds.
- [x] Python quality checks remain green.
- [x] Production dependencies have no known high-severity advisory.
- [x] No shadcn/ui, API client, state manager, browser, AI, or cloud dependency
      was introduced.

**Validation:**

- Frozen pnpm install completed with 457 packages.
- Prettier check passed.
- ESLint completed with zero warnings.
- TypeScript completed with no errors.
- Vitest: 1 test passed; measured coverage 100%.
- Next.js production build compiled and statically generated `/`.
- Production dependency audit found no known vulnerabilities.
- Python gate: 59 tests passed with 100% statement and branch coverage.
- Frontend dependencies consume approximately 540 MB; production output
  consumes approximately 5.2 MB.

**Commit message:**

```text
build(dashboard): bootstrap locked Next.js workspace
```

### Task M1-S3-T2 — Dashboard health and design foundation

**Status:** Complete

**Objective:** Establish a responsive, accessible dashboard shell with
source-owned shadcn/ui primitives and safe server-side API health integration.

**Files created:**

- `apps/dashboard/components.json`
- `apps/dashboard/src/app/error.tsx`
- `apps/dashboard/src/app/error.test.tsx`
- `apps/dashboard/src/app/loading.tsx`
- `apps/dashboard/src/app/loading.test.tsx`
- `apps/dashboard/src/components/app-shell.tsx`
- `apps/dashboard/src/components/app-shell.test.tsx`
- `apps/dashboard/src/components/health/api-health-panel.tsx`
- `apps/dashboard/src/components/health/health-status-card.tsx`
- `apps/dashboard/src/components/health/health-status-card.test.tsx`
- `apps/dashboard/src/components/ui/badge.tsx`
- `apps/dashboard/src/components/ui/button.tsx`
- `apps/dashboard/src/components/ui/button.test.tsx`
- `apps/dashboard/src/components/ui/card.tsx`
- `apps/dashboard/src/config/server.ts`
- `apps/dashboard/src/config/server.test.ts`
- `apps/dashboard/src/lib/api/health.ts`
- `apps/dashboard/src/lib/api/health.test.ts`
- `apps/dashboard/src/lib/utils.ts`
- `apps/dashboard/src/lib/utils.test.ts`
- `docs/frontend/DASHBOARD_SHELL.md`

**Files modified:**

- `.env.example`
- `README.md`
- `Task.md`
- `apps/dashboard/package.json`
- `apps/dashboard/src/app/globals.css`
- `apps/dashboard/src/app/page.tsx`
- `apps/dashboard/src/app/page.test.tsx`
- `apps/dashboard/src/test/setup.ts`
- `apps/dashboard/vitest.config.ts`
- `pnpm-lock.yaml`

**Locked dependencies added:**

- Radix Slot 1.3.3
- Class Variance Authority 0.7.1
- clsx 2.1.1
- Lucide React 1.27.0
- Tailwind Merge 3.6.0
- Tailwind animation utilities 1.4.0
- Zod 4.4.3
- axe-core 4.12.1 as a development-only accessibility engine

**Implementation summary:**

1. Added CLI-compatible shadcn/ui configuration for Tailwind v4, RSC,
   TypeScript, Lucide, CSS variables, and repository aliases.
2. Added source-owned Badge, Button, and Card primitives with composable typed
   variants.
3. Added semantic light/dark design tokens, visible focus behavior, selection
   color, and reduced-motion handling.
4. Built a responsive shell with skip navigation, primary navigation, status
   header, one main landmark, and labelled content regions.
5. Kept future modules visibly deferred without presenting non-functional
   controls as working links.
6. Added a server-only API URL policy that accepts explicit loopback HTTP and
   rejects remote hosts, credentials, query strings, and fragments.
7. Added a bounded, uncached liveness adapter with Zod contract validation and
   safe transport, HTTP, and contract error classification.
8. Added streamed loading, online, offline, and route failure states that do not
   rely on color alone.
9. Made the overview dynamically server-rendered so liveness is evaluated per
   request rather than captured during builds.
10. Added unit, component, integration-style, retry, semantic, and automated
    accessibility tests.

**Acceptance criteria:**

- [x] shadcn generation policy matches Tailwind v4 and the source aliases.
- [x] UI primitives are source-owned, reusable, and strictly typed.
- [x] The shell is responsive and uses semantic landmarks and headings.
- [x] Keyboard users receive skip navigation and visible focus indication.
- [x] Reduced-motion preferences are respected.
- [x] API configuration remains server-only and loopback-restricted.
- [x] Health fetches are bounded, uncached, and runtime validated.
- [x] Loading, online, offline, and route-error states are explicit and safe.
- [x] Automated axe checks report no detectable violations.
- [x] No full dashboard module, authentication, analytics, or browser runtime
      was introduced.

**Validation:**

- Frozen lockfile installation passed.
- Prettier, ESLint, and strict TypeScript passed.
- Vitest: 28 tests passed across 9 files.
- Frontend measured coverage: 100% statements, branches, functions, and lines.
- Axe found no detectable shell or route-error accessibility violations.
- Next.js production build compiled the overview as an on-demand dynamic route.
- Real FastAPI + production Next.js loopback smoke test rendered `Online`,
  `aios-api`, and the dashboard heading.
- Production dependency audit found no known vulnerabilities.
- Python gate: 59 tests passed with 100% statement and branch coverage.
- Frontend dependencies consume approximately 564 MB; production output
  consumes approximately 7.1 MB.

**Commit message:**

```text
feat(dashboard): add accessible application shell
```

### Task M1-S4-T1 — Container runtime and PostgreSQL/pgvector

**Status:** Complete

**Objective:** Install a bounded Apple Silicon container runtime and establish
a secure, reproducible local PostgreSQL 17 and pgvector 0.8.2 service.

**Files created:**

- `deployment/database/compose.yaml`
- `deployment/database/init/00-initialize.sh`
- `docs/database/POSTGRESQL_FOUNDATION.md`
- `scripts/check-database.sh`
- `scripts/database/common.sh`
- `scripts/database/configure.sh`
- `scripts/database/start.sh`
- `scripts/database/status.sh`
- `scripts/database/stop.sh`
- `scripts/database/verify.sh`
- `tests/database/configuration_test.sh`

**Files modified:**

- `.gitignore`
- `README.md`
- `Task.md`
- `docs/setup/PREREQUISITES.md`
- `scripts/doctor.sh`

**Host changes:**

- Installed native, user-local Colima 0.10.3 and Lima 2.2.0.
- Installed native, user-local Docker CLI 29.6.2 and Compose 5.3.1.
- Created the `aios` Colima profile with 2 CPUs, 2 GiB RAM, a 30 GiB sparse
  disk, Docker runtime, no Kubernetes, and only the repository writable.
- Pulled the digest-pinned arm64 PostgreSQL/pgvector image.
- Created ignored owner-only credentials and a durable named database volume.

**Implementation summary:**

1. Verified native release artifacts and published checksums before install.
2. Selected lightweight Colima to minimize idle overhead on the M1/16 GB Mac.
3. Pinned PostgreSQL 17 and pgvector 0.8.2 by immutable image digest.
4. Added loopback-only host ingress plus a separate internal service network.
5. Added SCRAM-SHA-256 authentication and independent random file secrets.
6. Created admin, non-login owner, migrator, and bounded application roles.
7. Prevented the application role from creating schema objects.
8. Added health, CPU, RAM, process, shared-memory, and shutdown limits.
9. Added configure, start, status, verify, and volume-preserving stop commands.
10. Proved vector SQL, role restrictions, restart persistence, and loopback TCP.

**Acceptance criteria:**

- [x] Every host binary is exact-versioned, native arm64, and user-local.
- [x] The Colima VM is bounded and does not run Kubernetes.
- [x] PostgreSQL and pgvector are versioned and digest pinned.
- [x] PostgreSQL publishes only on `127.0.0.1`.
- [x] Host authentication and stored passwords use SCRAM-SHA-256.
- [x] Independent credentials are ignored, mode `0600`, and never printed.
- [x] Least-privilege role attributes and ownership are enforced.
- [x] Health and container resource limits are configured.
- [x] Vector operations and durable restart persistence pass.
- [x] Ordinary stop preserves data; deletion remains approval-bound.

**Validation:**

- Database configuration and shell syntax tests passed.
- Rendered Compose validation passed.
- Live verification passed PostgreSQL 17, pgvector 0.8.2, SCRAM, role,
  vector-distance, persistence, loopback, architecture, and resource checks.
- Doctor tests passed and the bootstrap prerequisite profile reports ready.
- Python gate: 59 tests passed with 100% statement and branch coverage.
- Frontend gate: 28 tests passed with 100% coverage; formatting, linting,
  strict TypeScript, optimized build, and production advisory checks passed.
- Measured host use is about 161 MB for runtime binaries and 2.1 GB for the
  initialized Colima state, image, and database volume.

**Commit message:**

```text
build(database): add local PostgreSQL pgvector service
```

### Task M1-S4-T2 — SQLAlchemy and Alembic foundation

**Status:** Complete

**Objective:** Establish typed, resource-bounded PostgreSQL access,
transaction management, reversible schema migrations, API readiness
integration, and real-database validation.

**Files created:**

- `docs/database/PERSISTENCE_AND_MIGRATIONS.md`
- `infrastructure/database/pyproject.toml`
- `infrastructure/database/alembic.ini`
- `infrastructure/database/migrations/env.py`
- `infrastructure/database/migrations/script.py.mako`
- `infrastructure/database/migrations/versions/0001_database_baseline.py`
- `infrastructure/database/src/aios_database/__init__.py`
- `infrastructure/database/src/aios_database/config.py`
- `infrastructure/database/src/aios_database/engine.py`
- `infrastructure/database/src/aios_database/metadata.py`
- `infrastructure/database/src/aios_database/readiness.py`
- `infrastructure/database/src/aios_database/transaction.py`
- `apps/api/src/aios_api/adapters/__init__.py`
- `apps/api/src/aios_api/adapters/database_readiness.py`
- `scripts/database/migrate.sh`
- `scripts/database/check-persistence.sh`
- `tests/integration/database/__init__.py`
- `tests/integration/database/test_persistence.py`
- `tests/unit/database/__init__.py`
- `tests/unit/database/test_config.py`
- `tests/unit/database/test_engine.py`
- `tests/unit/database/test_metadata.py`
- `tests/unit/database/test_readiness.py`
- `tests/unit/database/test_transaction.py`
- `tests/unit/api/test_database_readiness.py`

**Files modified:**

- `.env.example`
- `README.md`
- `Task.md`
- `apps/api/pyproject.toml`
- `docs/backend/API_FOUNDATION.md`
- `pyproject.toml`
- `scripts/check-database.sh`
- `tests/database/configuration_test.sh`
- `uv.lock`

**Locked dependencies added:**

- SQLAlchemy 2.0.51
- psycopg and psycopg-binary 3.3.4
- Alembic 1.18.5
- Greenlet 3.5.4
- Mako 1.3.12

**Implementation summary:**

1. Added a dedicated `aios-database` workspace infrastructure package.
2. Added immutable loopback-only, secret-file-backed database settings.
3. Constructed structured redacted URLs without password interpolation.
4. Added a lazy async engine with bounded pool, connection, statement, and
   recycling limits.
5. Added typed async session factories and atomic transaction scopes.
6. Added deterministic SQLAlchemy constraint and index naming conventions.
7. Added a bounded readiness probe and API contract adapter.
8. Configured Alembic to migrate as `aios_migrator` while assuming the
   non-login `aios_owner` role.
9. Added a reversible baseline that owns the `aios_system` schema correctly.
10. Added opt-in real PostgreSQL tests with guaranteed test-table cleanup.

**Acceptance criteria:**

- [x] Persistence infrastructure is independently packaged.
- [x] Imports and engine creation perform no network connection.
- [x] Settings validate loopback and owner-only secret files.
- [x] Passwords and credential-bearing URLs are excluded from diagnostics.
- [x] Engine pools and database timeouts are resource-bounded.
- [x] Transactions commit, roll back, and close deterministically.
- [x] Constraint names are stable and migration-friendly.
- [x] Database readiness maps safely into the API health contract.
- [x] Migrations create objects as `aios_owner`, not the login role.
- [x] Baseline upgrade and downgrade are reversible.
- [x] Real PostgreSQL tests cover migrations, ownership, pgvector, readiness,
  commit, rollback, and cleanup.

**Validation:**

- Frozen dependency resolution contains 44 packages.
- Ruff formatting and linting passed.
- Strict mypy passed across 59 source and test files.
- Python gate: 79 tests passed, 2 explicit database tests skipped, with 100%
  statement and branch coverage.
- Real PostgreSQL gate: 2 integration tests passed.
- Alembic downgrade to base, clean upgrade to head, and current revision
  inspection passed.
- Current revision is `0001_database_baseline (head)`.
- Static Compose, migration policy, secret, and shell syntax checks passed.

**Commit message:**

```text
feat(database): establish persistence and migrations
```

### Task M1-S5-T1 — Structured observability

**Status:** Complete

**Objective:** Standardize safe machine-readable logs, correlation context,
build diagnostics, dependency events, and future resource telemetry contracts
across the API, worker, and database infrastructure.

**Files created:**

- `docs/operations/OBSERVABILITY_FOUNDATION.md`
- `infrastructure/observability/pyproject.toml`
- `infrastructure/observability/src/aios_observability/__init__.py`
- `infrastructure/observability/src/aios_observability/build.py`
- `infrastructure/observability/src/aios_observability/context.py`
- `infrastructure/observability/src/aios_observability/events.py`
- `infrastructure/observability/src/aios_observability/logging.py`
- `infrastructure/observability/src/aios_observability/redaction.py`
- `infrastructure/observability/src/aios_observability/telemetry.py`
- `apps/api/src/aios_api/middleware/observability.py`
- `tests/unit/api/test_observability.py`
- `tests/unit/observability/__init__.py`
- `tests/unit/observability/test_build.py`
- `tests/unit/observability/test_context.py`
- `tests/unit/observability/test_events.py`
- `tests/unit/observability/test_logging.py`
- `tests/unit/observability/test_redaction.py`
- `tests/unit/observability/test_telemetry.py`

**Files modified:**

- `.env.example`
- `README.md`
- `Task.md`
- `apps/api/pyproject.toml`
- `apps/api/src/aios_api/main.py`
- `apps/api/src/aios_api/middleware/correlation.py`
- `apps/worker/pyproject.toml`
- `apps/worker/src/aios_worker/main.py`
- `docs/backend/API_FOUNDATION.md`
- `docs/backend/WORKER_FOUNDATION.md`
- `docs/database/PERSISTENCE_AND_MIGRATIONS.md`
- `infrastructure/database/pyproject.toml`
- `infrastructure/database/src/aios_database/readiness.py`
- `pyproject.toml`
- `tests/unit/api/test_main.py`
- `tests/unit/database/test_readiness.py`
- `tests/unit/worker/test_main.py`
- `uv.lock`

**Implementation summary:**

1. Added a dependency-free `aios-observability` workspace package.
2. Defined a stable UTC JSON event schema with service, event, correlation,
   outcome, latency, message, and sanitized detail fields.
3. Added recursive key-based redaction with depth, length, and collection
   bounds and safe handling for unsupported objects.
4. Added async-safe correlation binding with deterministic context reset.
5. Added allowlisted build/runtime metadata and validated optional revisions.
6. Added unit-explicit resource snapshot and collector protocols without
   making unmeasured resource claims.
7. Added API completion/failure events sharing response correlation IDs.
8. Disabled raw Uvicorn access logs and routed lifecycle logs through JSON.
9. Added correlated worker start/stop lifecycle events and safe build details.
10. Added timed database readiness outcomes without connection or error detail.

**Acceptance criteria:**

- [x] Process logs are deterministic single-line JSON on stderr.
- [x] Timestamps are UTC and schema fields are validated.
- [x] Nested secret, token, credential, prompt, and document content is
  redacted.
- [x] Long, deep, large, or unsupported fields cannot leak unbounded data.
- [x] API events share the response correlation identifier.
- [x] Raw request targets and Uvicorn access lines are not logged.
- [x] Worker lifecycle events share one run identifier.
- [x] Database events contain only safe outcome and latency.
- [x] Build diagnostics exclude host, user, path, branch, and environment
  dumps.
- [x] Reconfiguration does not duplicate managed handlers.
- [x] Resource telemetry contracts carry explicit units and no fabricated
  measurements.

**Validation:**

- Ruff formatting and linting passed.
- Strict mypy passed across 75 source and test files.
- Python gate: 103 tests passed, 2 explicit database tests skipped, with 100%
  statement and branch coverage.
- Real PostgreSQL integration gate: 2 tests passed.
- Frontend gate: 28 tests passed with 100% coverage; formatting, linting,
  strict TypeScript, optimized build, and production advisory checks passed.
- Live API startup, request, and shutdown emitted JSON only; request events
  contained the returned correlation ID and no raw access path.
- Live worker start/stop emitted correlated JSON with a successful outcome.
- No new third-party dependency was introduced; the lock contains 45 packages.

**Commit message:**

```text
feat(observability): standardize service diagnostics
```

### Task M1-S5-T2 — Root commands and CI-equivalent validation

**Status:** Complete

**Objective:** Establish discoverable, reproducible root commands, deterministic
repository policy enforcement, an immutable API contract snapshot, and a
least-privilege CI workflow matching the local stateless quality gate.

**Files created:**

- `Makefile`
- `.github/workflows/quality.yml`
- `docs/api/openapi.json`
- `docs/operations/QUALITY_AND_CI.md`
- `scripts/bootstrap.sh`
- `scripts/__init__.py`
- `scripts/quality/__init__.py`
- `scripts/quality/common.sh`
- `scripts/quality/help.sh`
- `scripts/quality/format.sh`
- `scripts/quality/lint.sh`
- `scripts/quality/typecheck.sh`
- `scripts/quality/test-unit.sh`
- `scripts/quality/test-integration.sh`
- `scripts/quality/test-e2e.sh`
- `scripts/quality/test.sh`
- `scripts/quality/build.sh`
- `scripts/quality/policy.sh`
- `scripts/quality/check.sh`
- `scripts/quality/check_repository.py`
- `scripts/quality/export_openapi.py`
- `tests/scripts/quality_commands_test.sh`
- `tests/unit/scripts/__init__.py`
- `tests/unit/scripts/test_check_repository.py`
- `tests/unit/scripts/test_export_openapi.py`

**Files modified:**

- `README.md`
- `CONTRIBUTING.md`
- `Task.md`
- `docs/bootstrap/BOOTSTRAP_SPECIFICATION.md`
- `pyproject.toml`

**Implementation summary:**

1. Added thin Make targets for setup, formatting, linting, typing, tests,
   builds, policy validation, services, and the canonical stateless gate.
2. Added frozen uv/pnpm bootstrap behavior without installing host tools.
3. Added candidate-file checks for documentation links/anchors, high-confidence
   secrets, architecture boundaries, lockfiles, container digests, and
   hardened workflow structure.
4. Added deterministic OpenAPI export and byte-for-byte drift validation.
5. Added unit tests for policy failures, safe diagnostics, workflow hardening,
   and OpenAPI drift plus static shell/Make safety tests.
6. Added separate volume-preserving PostgreSQL commands and kept real database
   work outside the default stateless gate.
7. Added a GitHub Actions workflow with read-only permissions, frozen installs,
   timeouts, concurrency cancellation, and full-SHA action pins.
8. Kept Playwright, models, deployment, publishing, and CI database services
   explicitly deferred to their approved owning tasks.

**Acceptance criteria:**

- [x] Root commands are documented, discoverable, and thin.
- [x] Frozen installs detect Python and frontend lock drift.
- [x] `make check` covers formatting, lint, typing, tests, builds, policy, and
      the production dependency audit.
- [x] Policy checks include new non-ignored files before they are staged.
- [x] Suspected secret output never includes the matched value.
- [x] Architecture dependency direction is enforced.
- [x] OpenAPI drift fails without rewriting the committed snapshot.
- [x] Stateful database validation is explicit and volume-preserving.
- [x] Deferred E2E work is reported honestly.
- [x] CI is least privilege, timeout bounded, concurrency controlled, and uses
      immutable action revisions.
- [x] No AI model, browser runtime, deployment credential, or destructive
      cleanup behavior was introduced.

**Validation:**

- `make help`, `make doctor`, and frozen `make bootstrap` passed.
- Formatting, Ruff, ESLint, strict mypy across 81 source files, and strict
  TypeScript passed.
- Python gate: 114 tests passed, 2 explicit database tests skipped, with 100%
  statement and branch coverage.
- Frontend gate: 28 tests passed with 100% coverage.
- Five Python distributions and the optimized Next.js application built.
- Repository policy, OpenAPI drift, database configuration, shell syntax, and
  root-command safety tests passed.
- The frontend production dependency audit reported no known vulnerabilities.
- `make check` passed as the canonical CI-equivalent gate.
- Real PostgreSQL gate: 2 integration tests passed; shutdown preserved the
  named volume and the project Colima VM was stopped.

**Commit message:**

```text
ci: establish reproducible quality gates
```

### Task M1-S5-T3 — Milestone 1 acceptance and recovery exercise

**Status:** Complete

**Objective:** Prove the complete core platform is reproducible, recoverable
through migration and volume restart, healthy under live operation,
resource-appropriate on the target Mac, and ready for the Milestone 2 approval
decision.

**Files created:**

- `docs/roadmap/MILESTONE_1_EXIT_REVIEW.md`
- `docs/roadmap/MILESTONE_2_PLAN.md`
- `docs/operations/benchmarks/MILESTONE_1_CORE_IDLE.md`

**Files modified:**

- `README.md`
- `Task.md`
- `docs/operations/RESOURCE_BUDGET.md`
- `docs/roadmap/MASTER_ROADMAP.md`
- `docs/roadmap/MILESTONE_1_PLAN.md`

**Implementation summary:**

1. Defined the acceptance and recovery procedure before execution.
2. Reproduced Python and frontend dependencies from committed lockfiles.
3. Re-ran the full stateless quality and build gate.
4. Exercised real PostgreSQL integration behavior.
5. Downgraded Alembic to base and upgraded back to head.
6. Proved a generated marker survives volume-preserving stop/restart and then
   removed the acceptance-only table.
7. Ran API, worker, production dashboard, and PostgreSQL concurrently.
8. Verified live/ready API contracts, dashboard-to-API health, safe logs, and
   direct graceful SIGTERM handling.
9. Recorded five target-Mac warm-idle samples and their limitations.
10. Stopped all temporary processes, PostgreSQL, and Colima without deleting
    durable data.
11. Accepted Milestone 1 and converted Milestone 2 into session-sized tasks.

**Acceptance criteria:**

- [x] Clean initial repository and stopped-service state were confirmed.
- [x] Frozen bootstrap and `make check` passed.
- [x] PostgreSQL is healthy and loopback-only.
- [x] Migration rollback and forward recovery passed.
- [x] Real database tests and durable-volume restart passed.
- [x] API, worker, and production dashboard live behavior passed.
- [x] Graceful API and worker shutdown passed.
- [x] Core idle observations fit the provisional 3 GiB budget.
- [x] Measurement limitations and pre-existing host swap are explicit.
- [x] Temporary acceptance state was removed.
- [x] Milestone 1 exit evidence and Milestone 2 plan are documented.
- [x] Milestone 2 remains approval-bound.

**Validation:**

- Toolchain: uv 0.12.0, CPython 3.13.14, Node.js 24.18.1, pnpm 10.34.5,
  Colima 0.10.3, Docker 29.6.2, and Docker Compose 5.3.1.
- Python gate: 114 passed, 2 explicit database tests skipped, 100% coverage.
- Frontend gate: 28 passed, 100% coverage; production build and audit passed.
- Real PostgreSQL gate: 2 passed.
- Alembic recovered to `0001_database_baseline (head)`.
- API live/ready and dashboard root returned HTTP 200; dashboard rendered the
  local API online.
- Host application RSS was 176.0–176.5 MiB; PostgreSQL reported
  19.26–19.27 MiB; exposed Colima host processes reported about 406.5 MiB.
- Encrypted swap stayed at 4,285.81 MiB throughout the five samples; this was
  pre-existing system-wide usage, not attributed to AI-OS.
- The generated marker survived restart, the acceptance table was removed, and
  PostgreSQL/Colima finished stopped with the named volume preserved.

**Known limitations:**

- Default deployable API readiness does not yet inject the tested PostgreSQL
  adapter; this is assigned before user-facing conversation persistence.
- Full encrypted backup/isolated restore remains production-hardening work.
- Playwright browser acceptance and all local model measurements remain
  deferred to their explicitly approved tasks.

**Commit message:**

```text
docs: record core platform acceptance
```

## Milestone 2 — Local Model Gateway and Streaming Conversation

### Task M2-S1-T1 — Model gateway architecture and contracts

**Status:** Complete

**Objective:** Establish the provider-neutral, dependency-free contracts for
model profiles, streamed chat generation, safe normalized errors, cooperative
cancellation, event ordering, and bounded local resource admission.

**Files created:**

- `docs/ai/MODEL_GATEWAY_CONTRACTS.md`
- `packages/ai_engine/pyproject.toml`
- `packages/ai_engine/src/aios_ai_engine/__init__.py`
- `packages/ai_engine/src/aios_ai_engine/cancellation.py`
- `packages/ai_engine/src/aios_ai_engine/capabilities.py`
- `packages/ai_engine/src/aios_ai_engine/errors.py`
- `packages/ai_engine/src/aios_ai_engine/events.py`
- `packages/ai_engine/src/aios_ai_engine/ports.py`
- `packages/ai_engine/src/aios_ai_engine/requests.py`
- `packages/ai_engine/src/aios_ai_engine/resources.py`
- `tests/unit/ai_engine/__init__.py`
- `tests/unit/ai_engine/test_cancellation.py`
- `tests/unit/ai_engine/test_capabilities.py`
- `tests/unit/ai_engine/test_errors.py`
- `tests/unit/ai_engine/test_events.py`
- `tests/unit/ai_engine/test_requests.py`
- `tests/unit/ai_engine/test_resources.py`

**Files modified:**

- `README.md`
- `Task.md`
- `pyproject.toml`
- `scripts/quality/check_repository.py`
- `tests/unit/scripts/test_check_repository.py`
- `uv.lock`

**Implementation summary:**

1. Added the independently buildable `aios-ai-engine` workspace package with no
   third-party runtime dependency.
2. Added stable configuration profile identifiers and explicit capability
   negotiation.
3. Added immutable, runtime-canonicalized chat messages, sampling controls,
   token/time limits, and generation requests.
4. Hid prompt content and token deltas from object representations.
5. Added fixed safe public errors and code-derived retry policy.
6. Added normalized started/delta/completed/failed events with usage and finish
   contracts.
7. Added a stateful validator for request identity, contiguous sequence,
   start/terminal rules, and incomplete streams.
8. Added sticky, idempotent cancellation source/token behavior with normalized
   reasons and an awaitable signal.
9. Added one-heavy-slot admission requests, async lease/controller protocols,
   and separate application gateway/infrastructure provider ports.
10. Extended workspace builds, strict typing, coverage, first-party imports,
    and architecture policy to include the new module.

**Acceptance criteria:**

- [x] Public contracts contain no Ollama-specific type or model name.
- [x] The package has no third-party runtime dependency.
- [x] Requests are immutable, bounded, capability-explicit, and representation
      safe.
- [x] Event streams require a start, contiguous request-scoped events, and one
      terminal result.
- [x] Public errors cannot accept arbitrary provider messages.
- [x] Retryability is derived from stable normalized error codes.
- [x] Cancellation is sticky, idempotent, awaitable, and reasoned.
- [x] Admission is limited to one heavyweight interactive-generation slot.
- [x] Resource leases are async and idempotently releasable.
- [x] Gateway and provider protocols support typed streaming and cancellation.
- [x] Architecture policy prevents application/infrastructure imports.
- [x] No host installation, network connection, or model download occurred.

**Validation:**

- Ruff formatting and linting passed.
- Strict mypy passed across 96 source and test files.
- Focused AI-engine and architecture-policy suite: 69 tests passed.
- AI-engine statement and branch coverage: 100%.
- Full Python gate: 174 tests passed, 2 explicit database tests skipped, with
  100% statement and branch coverage across 1,020 statements.
- Frontend gate: 28 tests passed with 100% coverage; production build and audit
  passed.
- All six Python workspace distributions built successfully.
- The uv workspace lock now resolves 46 packages; the only addition is the
  local `aios-ai-engine` package.

**Commit message:**

```text
feat(ai-engine): define local model gateway contracts
```

### Task M2-S1-T2 — Deterministic model fake and conformance suite

**Status:** Complete

**Objective:** Provide deterministic, infrastructure-free streamed model
behavior for application tests and establish reusable behavioral conformance
checks for every future model provider.

**Files created:**

- `docs/ai/DETERMINISTIC_MODEL_FAKE.md`
- `packages/ai_engine/src/aios_ai_engine/testing/__init__.py`
- `packages/ai_engine/src/aios_ai_engine/testing/scripted_provider.py`
- `tests/conformance/__init__.py`
- `tests/conformance/ai_engine/__init__.py`
- `tests/conformance/ai_engine/provider.py`
- `tests/unit/ai_engine/test_provider_conformance.py`
- `tests/unit/ai_engine/test_scripted_provider.py`

**Files modified:**

- `README.md`
- `Task.md`

**Implementation summary:**

1. Added validated immutable script steps for text, injected waits, successful
   completion, and normalized failure.
2. Required every script to contain exactly one final terminal step.
3. Added a FIFO `ScriptedModelProvider` implementing the production provider
   port without infrastructure types.
4. Added profile discovery, capability, deterministic-seed, context-window,
   output-limit, and usage enforcement.
5. Added contiguous request-scoped event generation from scripts.
6. Added cancellation checks before generation and every script step.
7. Raced injected delays against cooperative cancellation and drained all
   helper tasks on token or outer task cancellation.
8. Normalized injected sleeper failure and queue exhaustion without exposing
   prompt or script content.
9. Added atomic script consumption for concurrent calls and explicit accepted
   request history for tests.
10. Added reusable conformance scenarios for discovery, valid streams, unknown
    profiles, unsupported capabilities, and pre-cancellation.

**Acceptance criteria:**

- [x] The fake implements `ModelProvider` without adapter-specific types.
- [x] Scripts are immutable, validated, deterministic, and FIFO.
- [x] Text is absent from script and event representations.
- [x] Valid streams pass the shared sequence validator.
- [x] Delays are injected and tests require no real elapsed-time wait.
- [x] Token cancellation works before, between, and during steps.
- [x] Outer task cancellation cleans up sleeper/cancellation helper tasks.
- [x] Profile, capability, seed, limit, usage, and exhaustion failures are safe.
- [x] Concurrent calls atomically consume distinct scripts.
- [x] Shared conformance checks accept any provider-neutral factory.
- [x] No dependency, runtime, socket, process, or model was added.

**Validation:**

- Ruff formatting and linting passed.
- Strict mypy passed across 103 source and test files.
- Focused AI-engine suite: 82 tests passed.
- AI-engine statement and branch coverage: 100% across 445 statements.
- Cancellation tests use event synchronization rather than timing guesses.
- Full Python gate: 196 tests passed, 2 explicit database tests skipped, with
  100% statement and branch coverage across 1,155 statements.
- Frontend gate: 28 tests passed with 100% coverage; production build and audit
  passed.
- All six Python workspace distributions built successfully.

**Commit message:**

```text
test(ai-engine): add deterministic gateway conformance
```

### Task V1.1-T1 — V1 scope reset and local Ollama runtime

**Status:** Complete

**Objective:** Freeze the reduced V1 scope and provision a verified,
loopback-only Ollama runtime without downloading a model.

**Files created:**

- `.ollama-version`
- `docs/roadmap/V1_PLAN.md`
- `docs/ai/OLLAMA_RUNTIME.md`
- `scripts/ollama/common.sh`
- `scripts/ollama/start.sh`
- `scripts/ollama/status.sh`
- `scripts/ollama/stop.sh`
- `scripts/ollama/verify.sh`
- `tests/ollama/configuration_test.sh`

**Files modified:**

- `.gitignore`
- `README.md`
- `docs/roadmap/MASTER_ROADMAP.md`
- `Makefile`
- `scripts/doctor.sh`
- `scripts/quality/help.sh`
- `scripts/quality/policy.sh`
- `tests/scripts/doctor_test.sh`
- `tests/scripts/quality_commands_test.sh`
- `Task.md`

**Implementation summary:**

1. Replaced the active enterprise roadmap with five focused V1 milestones.
2. Explicitly postponed agents, automation, voice, plugins, cloud, and other
   non-V1 work.
3. Verified Ollama `v0.30.8` and its native macOS archive against GitHub's
   published byte size and SHA-256 digest.
4. Installed the universal macOS runtime under user-owned `~/.local`.
5. Added explicit start, status, verification, and safe stop commands.
6. Bound the service to `127.0.0.1:11434` and added no login startup.
7. Added static policy tests and pinned-runtime doctor diagnostics.

**Acceptance criteria:**

- [x] The reduced V1 scope is the only active roadmap.
- [x] Ollama `0.30.8` is installed and version-pinned.
- [x] The official archive digest is verified before extraction.
- [x] Ollama listens only on `127.0.0.1:11434`.
- [x] The version and model-list API endpoints respond.
- [x] The model list is empty; no model was downloaded.
- [x] Start and stop are idempotent and validate the owned PID.
- [x] Ollama is stopped after validation.

**Validation:**

- Official archive: 142,959,514 bytes; published SHA-256 matched.
- Live API returned Ollama `0.30.8` and an empty model list.
- Listener inspection confirmed only `127.0.0.1:11434`.
- Repository gate: 196 Python tests passed, 2 database tests skipped, with
  100% statement and branch coverage.
- Dashboard gate: 28 tests passed with 100% coverage and production build.
- Strict type checks, linting, policy checks, six Python builds, and dependency
  audit passed.

**Commit message:**

```text
build(ai): provision local Ollama runtime
```

### Next proposed task — V1.1-T2

Compare compact current Qwen models for the 16 GB M1 target, select one default,
download it with explicit approval, and benchmark response quality, speed,
memory, and disk use before application integration.

### Task V1.1-T2 — Select and benchmark the V1 chat model

**Status:** Complete

**Objective:** Select one compact Qwen model for the 16 GB target, install it
locally, and accept or reject it using measured speed, quality, memory, swap,
and disk evidence.

**Files created:**

- `config/models/v1-chat.env`
- `docs/ai/V1_MODEL_SELECTION.md`
- `docs/operations/benchmarks/V1_CHAT_MODEL.md`
- `scripts/benchmarks/model-chat.sh`
- `tests/ai/model_configuration_test.sh`

**Files modified:**

- `README.md`
- `Makefile`
- `scripts/quality/help.sh`
- `scripts/quality/policy.sh`
- `tests/scripts/quality_commands_test.sh`
- `Task.md`

**Implementation summary:**

1. Compared Qwen 3.5 2B, 4B, and 9B plus Qwen 3 8B.
2. Selected Qwen 3.5 4B for its quality/headroom balance.
3. Downloaded only the selected model and pinned its resolved digest.
4. Capped context at 8K and concurrency at one.
5. Disabled thinking for responsive default chat.
6. Added a fixed warm-up and five-prompt benchmark.
7. Recorded latency, generation speed, strict instruction quality, model
   allocation, process RSS, disk use, and swap limitations.

**Acceptance criteria:**

- [x] The model is local and pinned by immutable digest.
- [x] All five measured prompts completed without server errors.
- [x] Median response time and token rate are measured.
- [x] Loaded runner RSS is below the 10 GB interactive target.
- [x] Existing high swap pressure and benchmark limitations are documented.
- [x] Structured JSON limitations have an explicit mitigation.
- [x] The model was unloaded and Ollama was stopped after measurement.

**Validation:**

- Digest:
  `2a654d98e6fba55d452b7043684e9b57a947e393bbffa62485a7aac05ee4eefd`
- Median total time: 1,113.9 ms.
- Median generation speed: 34.0 tokens/second.
- Strict instruction checks: 4/5.
- Loaded runner RSS: 3.89 GiB at 8K context.
- Local model storage: 3.2 GiB.
- Full gate: 196 Python tests passed, 2 database tests skipped, 28 frontend
  tests passed, 100% coverage, strict typing/linting, production builds, policy,
  and dependency audit passed.

**Commit message:**

```text
build(ai): select and benchmark V1 chat model
```

### Next proposed task — V1.1-T3

Implement the async Ollama streaming adapter behind the existing
provider-neutral model gateway, including capability discovery, structured
error mapping, cancellation, stream validation, mocked transport tests, and an
opt-in live smoke test against the pinned model.

### Task V1.1-T3 — Ollama streaming adapter

**Status:** Complete

**Objective:** Implement an async, cancellation-aware Ollama adapter behind the
provider-neutral model-provider port without leaking infrastructure details
into the AI engine.

**Files created:**

- `docs/ai/OLLAMA_STREAMING_ADAPTER.md`
- `infrastructure/model_runtime/pyproject.toml`
- `infrastructure/model_runtime/src/aios_model_runtime/__init__.py`
- `infrastructure/model_runtime/src/aios_model_runtime/config.py`
- `infrastructure/model_runtime/src/aios_model_runtime/ollama.py`
- `tests/unit/model_runtime/__init__.py`
- `tests/unit/model_runtime/test_config.py`
- `tests/unit/model_runtime/test_ollama.py`
- `tests/integration/model_runtime/test_live_ollama.py`

**Files modified:**

- `README.md`
- `pyproject.toml`
- `uv.lock`
- `Task.md`

**Implementation summary:**

1. Added an independently buildable HTTPX-based model-runtime package.
2. Added immutable profile configuration with loopback-only endpoint
   validation and pinned model digest.
3. Translated messages, limits, sampling, non-thinking mode, and keep-alive to
   Ollama's streaming chat request.
4. Parsed NDJSON into contiguous normalized start, delta, completion, and
   failure events.
5. Raced blocked header and body reads against cooperative cancellation.
6. Enforced a whole-request timeout and response cleanup.
7. Normalized capacity, connection, HTTP, malformed stream, usage, and timeout
   failures without exposing raw provider content.
8. Added owned-versus-injected HTTP client lifecycle handling.
9. Passed shared provider conformance with a socket-free mocked transport.
10. Added an opt-in live smoke test that verifies the installed digest before
    streaming one exact response.

**Acceptance criteria:**

- [x] The adapter implements `ModelProvider`.
- [x] The AI engine retains no HTTPX or Ollama dependency.
- [x] Successful streams are request-scoped, contiguous, and terminal.
- [x] Cancellation interrupts a blocked stream and closes the response.
- [x] Whole-request timeout produces a safe terminal failure.
- [x] Provider messages and prompts cannot enter public errors.
- [x] Normal tests open no real sockets.
- [x] The live test verifies the pinned digest and streams successfully.
- [x] Ollama is stopped after live validation.

**Validation:**

- Mocked model-runtime and regression suite: 241 passed, 3 expected skips.
- Python statement and branch coverage: 100% across 1,349 statements.
- Dashboard suite: 28 passed with 100% coverage.
- Strict mypy passed across 110 source and test files.
- Live pinned-digest model smoke test: 1 passed in 3.93 seconds.

**Commit message:**

```text
feat(ai): add Ollama streaming adapter
```

### Next proposed task — V1.1-T4

Create the minimal conversation and message persistence model in PostgreSQL,
including migrations, repositories, ordering, rename/delete operations, and
tests. Streaming API composition will follow once durable conversation IDs and
message history exist.

### Task V1.1-T4 — Conversation and message persistence

**Status:** Complete

**Objective:** Persist conversations and deterministically ordered messages in
PostgreSQL through a transaction-scoped async repository.

**Files created:**

- `docs/database/CONVERSATION_PERSISTENCE.md`
- `infrastructure/database/migrations/versions/0002_conversations.py`
- `infrastructure/database/src/aios_database/conversations/__init__.py`
- `infrastructure/database/src/aios_database/conversations/models.py`
- `infrastructure/database/src/aios_database/conversations/records.py`
- `infrastructure/database/src/aios_database/conversations/repository.py`
- `tests/unit/database/conversations/__init__.py`
- `tests/unit/database/conversations/test_models.py`
- `tests/unit/database/conversations/test_records.py`
- `tests/unit/database/conversations/test_repository.py`
- `tests/integration/database/test_conversations.py`

**Files modified:**

- `README.md`
- `docs/database/PERSISTENCE_AND_MIGRATIONS.md`
- `tests/database/configuration_test.sh`
- `tests/integration/database/test_persistence.py`
- `Task.md`

**Implementation summary:**

1. Added UUID conversation and message tables in `aios_system`.
2. Added bounded title/content and allowed-role database constraints.
3. Added unique zero-based `(conversation_id, position)` ordering.
4. Added cascading message deletion and least-privilege app grants.
5. Added immutable records with confidential message content hidden from
   representations.
6. Added create, get, recent-list, rename, delete, append, and ordered-history
   repository operations.
7. Kept commit/rollback ownership in the caller's transaction scope.
8. Serialized concurrent appenders through a parent-row update lock before
   assigning the next position.
9. Added socket-free unit tests and real PostgreSQL lifecycle/concurrency tests.
10. Proved migration downgrade and re-upgrade with the database volume
    preserved.

**Acceptance criteria:**

- [x] Conversation/message IDs are application-generated UUIDs.
- [x] Titles and message content are bounded and validated in code and SQL.
- [x] Message content is excluded from record representations.
- [x] History is uniquely and deterministically ordered.
- [x] Concurrent appends produce positions without duplicates.
- [x] Rename and list update/use conversation activity timestamps.
- [x] Deleting a conversation cascades to its messages.
- [x] Missing records return `None` or `False`.
- [x] Repository methods do not commit.
- [x] Migration `0002` upgrades, downgrades, and re-upgrades cleanly.

**Validation:**

- Focused unit suite: 16 passed; new conversation code had 100% coverage.
- Real PostgreSQL suite: 3 passed, including concurrent append and cascade.
- PostgreSQL verification: version 17, pgvector 0.8.2, roles, SCRAM,
  persistence, loopback binding, and limits passed.
- Strict mypy passed across 119 source and test files.
- Full Python gate: 257 passed, 4 expected skips, with 100% statement and
  branch coverage across 1,478 statements.
- Dashboard gate: 28 passed with 100% coverage; production build and dependency
  audit passed.

**Commit message:**

```text
feat(database): persist conversations and messages
```

### Next proposed task — V1.1-T5

Compose the conversation repository and Ollama adapter into FastAPI endpoints
for conversation CRUD and a typed streaming chat response. Persist the user
message before generation, persist the completed assistant message atomically,
propagate client disconnect cancellation, and cover the API with deterministic
integration and contract tests.

### Task V1.1-T5 — Conversation CRUD and streaming chat API

**Status:** Complete

**Objective:** Connect durable PostgreSQL conversation history to the local
Ollama model through versioned FastAPI CRUD and SSE endpoints.

**Files created:**

- `apps/api/src/aios_api/application/conversations.py`
- `apps/api/src/aios_api/routes/conversations.py`
- `apps/api/src/aios_api/runtime.py`
- `docs/backend/CONVERSATION_AND_CHAT_API.md`
- `tests/integration/api/test_conversations.py`
- `tests/unit/api/test_conversation_application.py`

**Files modified:**

- `README.md`
- `apps/api/pyproject.toml`
- `apps/api/src/aios_api/config.py`
- `apps/api/src/aios_api/main.py`
- `apps/api/src/aios_api/models.py`
- `docs/api/openapi.json`
- `tests/unit/api/test_main.py`
- `uv.lock`
- `Task.md`

**Implementation summary:**

1. Added create, list, retrieve, rename, and delete conversation endpoints.
2. Added provider-neutral JSON Server-Sent Events for local chat generation.
3. Composed ordered database history into bounded model requests.
4. Committed user messages before generation and assistant messages only after
   successful completion.
5. Prevented partial assistant persistence on errors, empty output, incomplete
   streams, and storage failures.
6. Propagated client disconnects through cooperative cancellation.
7. Added a lazy production resource factory with database and HTTP cleanup.
8. Removed the HTTP client's five-second default timeout so cold model loading
   uses the explicit 120-second generation deadline.
9. Updated the generated OpenAPI contract and API documentation.

**Acceptance criteria:**

- [x] CRUD is available under `/api/v1/conversations`.
- [x] Chat streams normalized, valid JSON SSE events.
- [x] Conversation history is included in each generation request.
- [x] User input persists before model execution.
- [x] Only completed assistant text persists.
- [x] Missing resources and unavailable services return structured errors.
- [x] Production resources close during application shutdown.
- [x] Cold-start generation works on the target Mac.

**Validation:**

- Full Python suite: 268 passed, 4 expected opt-in skips.
- Backend coverage: 98.17% across 1,713 statements.
- Dashboard suite: 28 passed with 100% coverage.
- Strict Ruff and mypy checks passed across 124 source/test files.
- Real PostgreSQL + cold Ollama smoke test streamed four ordered events and
  persisted `LOCAL API READY` as the assistant response.
- Disposable live-test conversation was deleted after verification.

**Commit message:**

```text
feat(api): add streaming conversation endpoints
```

### Next proposed task — V1.1-T6

Build the usable dashboard chat screen: conversation sidebar, create/select
conversation actions, message history, prompt composer, incremental SSE
rendering, loading/error states, and responsive styling against the completed
API.

### Task V1.1-T6 — Functional chat dashboard

**Status:** Complete

**Objective:** Deliver a responsive browser interface for durable local
conversations and incrementally streamed Ollama responses.

**Files created:**

- `apps/dashboard/src/app/api/conversations/[[...path]]/route.ts`
- `apps/dashboard/src/app/api/conversations/route.test.ts`
- `apps/dashboard/src/components/chat/chat-workspace.tsx`
- `apps/dashboard/src/components/chat/chat-workspace.test.tsx`
- `apps/dashboard/src/lib/api/conversations.ts`
- `apps/dashboard/src/lib/api/conversations.test.ts`
- `docs/frontend/CHAT_DASHBOARD.md`

**Files modified:**

- `README.md`
- `Task.md`
- `apps/dashboard/src/app/loading.tsx`
- `apps/dashboard/src/app/page.test.tsx`
- `apps/dashboard/src/app/page.tsx`
- `apps/dashboard/src/components/app-shell.test.tsx`
- `apps/dashboard/src/components/app-shell.tsx`
- `apps/dashboard/src/test/setup.ts`

**Implementation summary:**

1. Replaced the placeholder overview with a focused local chat workspace.
2. Added a responsive recent-conversation sidebar and durable history loading.
3. Added automatic and explicit conversation creation.
4. Added optimistic user messages and incremental assistant token rendering.
5. Added keyboard submission, Shift+Enter, loading, empty, and failure states.
6. Added a restricted same-origin Next.js proxy to avoid browser CORS and
   backend-configuration exposure.
7. Added Zod validation for all conversation JSON and generation SSE events.
8. Added fragmented stream parsing and provider-neutral failure handling.
9. Preserved accessible landmarks, announcements, labels, focus states, and
   reduced-motion behavior.

**Acceptance criteria:**

- [x] Conversations can be created and selected.
- [x] Persisted message history loads in deterministic order.
- [x] User messages render immediately.
- [x] Assistant output renders incrementally from SSE.
- [x] The composer prevents duplicate submissions while streaming.
- [x] Empty, loading, transport, history, creation, and model errors are clear.
- [x] Enter submits and Shift+Enter inserts a newline.
- [x] The layout adapts between mobile and desktop.
- [x] Browser traffic remains same-origin and backend targets stay loopback-only.

**Validation:**

- Dashboard: 49 tests passed.
- Dashboard coverage: 97.45% statements, 96.32% branches, 100% functions, and
  98.63% lines.
- Full Python suite: 268 passed with 4 expected opt-in skips and 98.17%
  coverage.
- Ruff, ESLint, strict mypy, strict TypeScript, formatting, repository policy,
  package builds, Next.js production build, and dependency audit passed.
- Production Next.js proxy streamed `DASHBOARD READY` from real Qwen through
  FastAPI and PostgreSQL, then retrieved both persisted messages.
- Disposable live-test conversation was deleted and temporary services stopped.

**Commit message:**

```text
feat(dashboard): add local streaming chat
```

### Next proposed task — V1.1-T7

Add conversation management and search: rename and delete controls, a searchable
recent-conversation list, confirmation for destructive deletion, and
corresponding backend title/content search support.

### Task V1.1-T7 — Conversation management and search

**Status:** Complete

**Objective:** Make prior conversations discoverable and manageable from the
dashboard without compromising durable history or deletion safety.

**Files created:**

- `docs/features/CONVERSATION_MANAGEMENT_AND_SEARCH.md`

**Files modified:**

- `README.md`
- `Task.md`
- `apps/api/src/aios_api/application/conversations.py`
- `apps/api/src/aios_api/routes/conversations.py`
- `apps/dashboard/src/components/chat/chat-workspace.test.tsx`
- `apps/dashboard/src/components/chat/chat-workspace.tsx`
- `apps/dashboard/src/lib/api/conversations.test.ts`
- `apps/dashboard/src/lib/api/conversations.ts`
- `docs/api/openapi.json`
- `docs/backend/CONVERSATION_AND_CHAT_API.md`
- `infrastructure/database/src/aios_database/conversations/repository.py`
- `tests/integration/api/test_conversations.py`
- `tests/integration/database/test_conversations.py`
- `tests/unit/api/test_conversation_application.py`
- `tests/unit/database/conversations/test_repository.py`

**Implementation summary:**

1. Added case-insensitive search over conversation titles and message content.
2. Used a correlated `EXISTS` query to prevent duplicate conversation results.
3. Escaped `%`, `_`, and backslash so user search text is treated literally.
4. Preserved recent-activity ordering and bounded pagination.
5. Added a bounded `q` parameter to the existing list API.
6. Added a debounced dashboard search field.
7. Added inline rename with mouse, Enter, Escape, save, and cancel behavior.
8. Added explicit delete confirmation and safe selected-state cleanup.
9. Added normalized frontend transport and mutation errors.
10. Updated the generated OpenAPI contract and feature documentation.

**Acceptance criteria:**

- [x] Search matches conversation titles and message content.
- [x] Matching is case-insensitive and wildcard characters remain literal.
- [x] Search results contain no duplicates and retain recent ordering.
- [x] Search requests are bounded and debounced.
- [x] Conversations can be renamed inline.
- [x] Blank rename submissions are rejected.
- [x] Deletion requires explicit confirmation.
- [x] Deleting the selected conversation clears its displayed history.
- [x] Mutation and search failures remain visible and recoverable.

**Validation:**

- Full Python suite: 269 passed with 4 expected opt-in skips.
- Backend coverage: 98.18%; conversation repository search coverage: 100%.
- Dashboard: 57 tests passed with 97.66% statements, 95.67% branches, 100%
  functions, and 98.9% lines.
- Real PostgreSQL verified title search, message-content search,
  case-insensitivity, literal wildcard handling, and no-match behavior.
- Production Next.js proxy verified create, case-insensitive search, rename,
  post-rename search, confirmed delete, and absence after deletion.
- Disposable live data was removed and temporary services were stopped.

**Commit message:**

```text
feat(conversations): add management and search
```

### Next proposed task — V1.2-T1

Add document ingestion foundations for PDF, TXT, and Markdown: validated upload,
local file storage, document metadata persistence, safe text extraction, and
document listing/deletion. Chunking, embeddings, and retrieval will follow in
the next task.
