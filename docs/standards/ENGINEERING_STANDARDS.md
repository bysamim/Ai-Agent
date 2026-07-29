# Engineering Standards

## Purpose

These standards define how AI-OS code, tests, configuration, operations, and
documentation are produced. They are quality gates, not optional preferences.

## Architecture

- Apply dependency inversion at infrastructure boundaries.
- Keep route handlers, graph nodes, CLI commands, and React components thin.
- Put business behavior in typed domain or application services.
- Use dependency injection through explicit constructors or composition
  functions; avoid global service locators.
- Prefer cohesive modules and composition over inheritance.
- Do not create abstractions without a real boundary or substitution need.
- Maintain one authoritative implementation of shared behavior.

### Python

- Target version and toolchain will be locked during bootstrap.
- Require type annotations for public and application-layer code.
- Use Pydantic models at input/output boundaries, not as every domain entity.
- Use SQLAlchemy repositories in infrastructure adapters.
- Represent expected domain failures with typed exceptions or results.
- Never catch broad exceptions without adding context and either handling or
  re-raising.
- Use timezone-aware UTC timestamps internally.
- Pass clock and identifier providers where deterministic behavior matters.

### TypeScript and React

- Enable strict TypeScript.
- Prefer server components unless interactivity requires a client component.
- Keep remote server state distinct from local presentation state.
- Validate data at untrusted runtime boundaries.
- Build accessible components and preserve shadcn/ui customization locally.
- Do not duplicate generated API types with handwritten interfaces.

### APIs and events

- Routes are resource-oriented and versioned when compatibility requires it.
- Validate request size and type at the edge.
- Use a consistent machine-readable error envelope with correlation ID.
- Require idempotency keys for retryable side-effecting requests.
- Version persisted workflow state, prompts, plugins, and public events.
- Never expose internal stack traces or filesystem paths.

### Data

- All schema changes use reversible Alembic migrations where feasible.
- Do not edit an applied migration.
- Wrap one business operation in one transaction boundary.
- Avoid implicit lazy database access outside repository operations.
- Use stable IDs; do not expose sequential database identifiers externally.
- Implement deletion and retention behavior alongside new durable data.

### Configuration and secrets

- Use typed settings loaded from environment and documented local profiles.
- Commit example values, never credentials or tokens.
- Fail fast on missing required configuration.
- Redact secret fields and sensitive document content from telemetry.
- Do not use environment variables as an unstructured feature database.

### Logging and observability

- Emit structured logs with timestamp, level, service, event name, correlation
  ID, and run ID when relevant.
- Use stable event names instead of prose-only log messages.
- Record latency, outcome, and resource metrics at external boundaries.
- Do not log full prompts, uploaded content, authorization data, or secrets by
  default.
- Health checks report process liveness; readiness checks verify required
  dependencies without performing expensive inference.

### Error handling and resilience

- Define timeout and cancellation behavior for every external call.
- Retry only transient failures, with bounded exponential backoff and jitter.
- Require idempotency before retrying side effects.
- Preserve original causal context while returning safe public errors.
- Route exhausted durable jobs to an inspectable failed state.
- Degrade optional services explicitly; never silently change security policy.

### Security

- Treat model output and retrieved content as untrusted.
- Authorize tool execution independently of prompts.
- Require explicit policy for file, browser, shell, publishing, and future
  financial capabilities.
- Validate paths against configured roots and prevent traversal.
- Pin dependencies and scan code, containers, and lockfiles.
- Protect state-changing browser/API flows against cross-site request attacks.
- Keep audit logs for approvals and externally visible actions.

## Folder structure

- Production code lives in `apps`, `packages`, or `infrastructure`.
- Unit tests live near or parallel to their owning package according to the
  bootstrap convention; cross-module tests live in root `tests`.
- Documentation lives under `docs` by concern.
- Operational scripts live in `scripts` and must be non-interactive where
  automation requires it.
- Generated artifacts are clearly marked and excluded from manual editing.

## Dependencies

- Python and JavaScript dependencies use lockfiles.
- Add dependencies to the smallest owning package.
- Every addition documents purpose, license suitability, maintenance health,
  resource cost, and alternatives considered when non-trivial.
- Production code must not depend on development-only packages.
- Updates run through tests and migration compatibility checks.

## Implementation plan

Quality tooling is introduced with each language bootstrap:

- formatting, linting, typing, unit tests, coverage reporting;
- secret and dependency scanning;
- architecture boundary tests;
- migration and OpenAPI drift checks;
- build and end-to-end test commands;
- repeatable local CI script.

## Step-by-step tasks

For every implementation task:

1. State the objective and acceptance criteria.
2. Identify files created and modified.
3. Implement the smallest complete vertical change.
4. Add or update tests and documentation.
5. Run focused checks, then relevant broader checks.
6. Review logs, error paths, security, and resource effects.
7. Record validation evidence and an atomic commit message.
8. Name one next task without starting a new milestone.

## Acceptance criteria

A change is done when:

- behavior meets documented acceptance criteria;
- types, formatting, linting, and tests pass;
- architecture boundaries remain intact;
- error, cancellation, and security paths are handled;
- migrations and configuration are documented;
- no secrets, dead code, or unexplained duplication are introduced;
- user-facing behavior and operational documentation are updated;
- the commit scope is coherent and reviewable.

## Testing strategy

### Test layers

- **Unit:** pure policies, transformations, and use cases with fakes.
- **Contract:** every port implementation passes the owning contract suite.
- **Integration:** real PostgreSQL, pgvector, model adapter boundaries, parsers,
  and artifact storage.
- **End-to-end:** critical dashboard workflows and streamed events.
- **Evaluation:** RAG relevance, citations, memory behavior, and agent output.
- **Performance:** target-hardware latency, throughput, memory, and disk growth.
- **Security:** permissions, injection resistance, malicious files, redaction,
  and dependency scanning.

Tests must be deterministic by default. Model-quality evaluations use pinned
datasets and thresholds, and are separated from fast unit tests.

### Coverage

Coverage is evidence, not the goal. New domain and application behavior requires
meaningful branch coverage, including failure cases. Repository-wide numerical
thresholds will be selected after the first baseline instead of encouraging
low-value tests.

## Future improvements

- Signed release artifacts and software bills of materials
- Automated architecture and documentation diagrams
- Mutation testing for critical policy modules
- Reproducible performance baselines across supported hardware profiles
- Formal threat models for plugins, browser automation, and remote execution

## References

- [Product requirements](../product/PRODUCT_REQUIREMENTS.md)
- [System architecture](../architecture/SYSTEM_ARCHITECTURE.md)
- [Module boundaries](../architecture/MODULE_BOUNDARIES.md)
