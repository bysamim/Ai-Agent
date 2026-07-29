# Definition of Done

## Purpose

The Definition of Done is the release gate for every task. A checkbox may be
marked not applicable only with a short reason in `Task.md` or the pull request.
Completion means evidence exists, not merely that implementation stopped.

## Task readiness

- [ ] The task was approved and fits one coding session.
- [ ] Objective, scope, files, dependencies, risks, and acceptance criteria are
      documented.
- [ ] Required architectural decisions or RFCs exist.
- [ ] The working tree was inspected and unrelated changes were preserved.

## Architecture and implementation

- [ ] Domain behavior is separate from transports and infrastructure.
- [ ] Module ownership and dependency direction are preserved.
- [ ] Public contracts and persisted state are versioned where necessary.
- [ ] Configuration is typed, documented, validated, and contains no secrets.
- [ ] Error, timeout, cancellation, retry, and idempotency behavior is explicit.
- [ ] No dead code, duplicated logic, unexplained abstraction, or hardcoded
      machine-specific value remains.
- [ ] Code is readable, typed, and consistent with repository naming rules.

## Data and compatibility

- [ ] Schema changes use migrations and were tested forward.
- [ ] Rollback or forward-recovery behavior is documented.
- [ ] Retention, export, deletion, and backup impact were reviewed.
- [ ] API, event, prompt, workflow-state, and plugin compatibility were reviewed.
- [ ] Existing user data remains safe through failure and cancellation.

## Security and privacy

- [ ] Inputs, uploads, paths, and external content are validated as untrusted.
- [ ] Authorization and tool permissions are enforced outside model prompts.
- [ ] Externally visible or irreversible actions have approval controls.
- [ ] Secrets and personal content are absent from source, logs, tests, fixtures,
      and build artifacts.
- [ ] Dependency and threat impact were reviewed.

## Testing and evaluation

- [ ] New behavior has meaningful unit coverage, including failure paths.
- [ ] Relevant adapter contract and integration tests pass.
- [ ] Critical user workflows have applicable end-to-end coverage.
- [ ] AI behavior changes include pinned evaluation cases and thresholds.
- [ ] Tests are deterministic or explicitly separated as evaluations.
- [ ] Regression checks pass.

## Quality and operations

- [ ] Formatting, linting, and type checking pass.
- [ ] Database migration and API/client drift checks pass when applicable.
- [ ] Structured logs, metrics, health, and diagnostic behavior are adequate.
- [ ] Resource-sensitive behavior was measured on or against the M1/16 GB
      profile.
- [ ] Builds and documented local commands succeed from a clean environment.
- [ ] Failure recovery and operational rollback were exercised where risky.

## Documentation and delivery

- [ ] Architecture, API, configuration, operations, and user documentation are
      updated.
- [ ] Relative documentation links resolve.
- [ ] `Task.md` records files changed, implementation summary, validation
      evidence, acceptance results, commit message, and next proposed task.
- [ ] The commit is atomic and uses the repository convention.
- [ ] The remote branch is synchronized and the working tree is clean.
- [ ] A new milestone was not started without explicit approval.

## Task handoff

The final task report should state:

1. the delivered outcome;
2. key architectural choices;
3. files created and modified;
4. exact validation performed and any untested behavior;
5. commit identifier and remote status;
6. known risks or deferred work;
7. one next proposed task requiring approval when appropriate.

## References

- [Engineering standards](ENGINEERING_STANDARDS.md)
- [Git workflow](GIT_WORKFLOW.md)
- [Pull request template](../../.github/pull_request_template.md)
