# Contributing to AI-OS

## Purpose

This repository is developed as a sequence of documented, session-sized tasks.
Changes must preserve local-first behavior, clean module boundaries, user data
control, and the target Mac's resource limits.

## Before starting

1. Read the [product requirements](docs/product/PRODUCT_REQUIREMENTS.md),
   [system architecture](docs/architecture/SYSTEM_ARCHITECTURE.md), and
   [engineering standards](docs/standards/ENGINEERING_STANDARDS.md).
2. Confirm the task is approved and recorded in `Task.md`.
3. Ensure the working tree is clean or identify unrelated user changes that
   must be preserved.
4. Create or update an ADR/RFC when the change alters an architectural decision,
   public contract, durable schema, security boundary, or operating model.

## Development workflow

1. Define the objective, affected files, risks, tests, and acceptance criteria.
2. Update design documentation before implementation when behavior or
   architecture changes.
3. Implement the smallest complete vertical slice.
4. Run focused tests followed by the relevant repository quality checks.
5. Review configuration, migrations, observability, security, cancellation, and
   resource impact.
6. Update `Task.md` with validation evidence and the next proposed task.
7. Commit one coherent change and push it to the private remote.

Do not begin a new milestone without explicit owner approval.

Before committing, run the canonical stateless gate from the repository root:

```text
make check
```

Run `make test-database` as an explicit stateful gate when a change affects
PostgreSQL, migrations, persistence, or database readiness. It starts and
migrates the service without deleting its durable volume.

## Branches and pull requests

The current single-owner workflow may commit approved tasks directly to `main`.
Once application code or another contributor is introduced, use short-lived
branches named with one of these prefixes:

```text
feature/<scope>
fix/<scope>
docs/<scope>
chore/<scope>
```

Keep branches focused and rebase or merge only after quality checks pass. Pull
requests must use `.github/pull_request_template.md` and satisfy the
[Definition of Done](docs/standards/DEFINITION_OF_DONE.md).

Protected-branch rules should require the repository quality workflow. Run the
same `make check` gate locally and record task-specific evidence in `Task.md`.

## Commit conventions

Use an imperative Conventional Commit subject:

```text
<type>(optional-scope): <concise outcome>
```

Supported types:

- `feat`: user-visible capability
- `fix`: defect correction
- `docs`: documentation only
- `test`: test-only change
- `refactor`: behavior-preserving restructuring
- `perf`: measured performance improvement
- `build`: build system or dependency change
- `ci`: continuous-integration change
- `chore`: repository maintenance
- `revert`: reversal of an earlier commit

Examples:

```text
docs: define repository governance
feat(chat): stream typed conversation events
fix(memory): enforce project scope during retrieval
```

Commits must not mix unrelated refactoring, formatting, and feature behavior.
Do not commit secrets, local data, generated models, database volumes, browser
profiles, logs, or user documents.

## Git identity

Set an identity intentionally before authoring commits. A GitHub-provided
no-reply email can keep a personal address private:

```text
git config user.name "Your Name"
git config user.email "YOUR_GITHUB_NOREPLY_EMAIL"
```

These commands configure only this repository. Do not rewrite published commit
history merely to change identity without coordinating the migration.

## Reviews

Reviewers should prioritize:

1. Correct behavior and clear acceptance evidence
2. Security, privacy, and irreversible side effects
3. Architecture and data ownership boundaries
4. Error, cancellation, retry, and recovery behavior
5. Tests, observability, and operational support
6. Target-hardware resource cost
7. Readability and documentation

## Reporting security issues

Do not open a public issue containing credentials, personal documents, exploit
details, or private runtime data. Report the issue privately to the repository
owner, preserve relevant redacted evidence, and rotate exposed secrets.

## References

- [Git workflow](docs/standards/GIT_WORKFLOW.md)
- [Configuration and secrets](docs/standards/CONFIGURATION_AND_SECRETS.md)
- [Definition of Done](docs/standards/DEFINITION_OF_DONE.md)
- [ADR template](docs/templates/ADR_TEMPLATE.md)
- [RFC template](docs/templates/RFC_TEMPLATE.md)
