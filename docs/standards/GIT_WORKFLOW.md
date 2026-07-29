# Git Workflow

## Purpose

This policy keeps AI-OS history recoverable, reviewable, and free of private
runtime data. It applies to local commits, branches, pull requests, releases,
and the private remote repository.

## Repository model

- `main` is the authoritative, releasable branch.
- Every commit on `main` must meet the Definition of Done for its scope.
- Approved documentation-only foundation tasks may commit directly to `main`
  while the project has one owner and no automated checks.
- Application development uses short-lived task branches once CI is available
  or when concurrent work begins.
- Long-lived feature, environment, and personal branches are prohibited.

## Branch naming

```text
feature/<short-scope>
fix/<short-scope>
docs/<short-scope>
chore/<short-scope>
```

Use lowercase words separated by hyphens. A branch represents one approved task,
not an entire milestone.

## Commit policy

Commits use Conventional Commit subjects and describe an outcome. Each commit:

- is atomic and safe to review independently;
- includes tests and documentation required by its behavior;
- leaves the repository in a valid state;
- avoids unrelated formatting or generated-file churn;
- contains no secrets or local runtime data;
- uses an intentionally configured author identity.

Do not amend or force-push commits already shared on `main`. If published
history contains a credential, revoke the credential immediately; deleting it
from a later commit is insufficient.

## Pull requests

A pull request must:

- link the approved task and applicable decision records;
- explain behavior, tradeoffs, risks, rollback, and validation;
- remain small enough to review coherently;
- pass the pull-request template and Definition of Done;
- resolve review findings before merge;
- avoid silent scope expansion.

Use squash merge for a noisy development branch or preserve individual commits
when each is independently meaningful. The resulting `main` history must remain
clear.

## Quality gates

The exact automated commands will be introduced with language bootstrap. The
required gate categories are:

1. formatting and linting;
2. Python and TypeScript type checking;
3. unit, contract, integration, and applicable end-to-end tests;
4. architecture-boundary validation;
5. dependency and secret scanning;
6. migration consistency;
7. OpenAPI/client contract consistency;
8. documentation links and generated-file drift;
9. production builds;
10. target-hardware checks for resource-sensitive changes.

Until automation exists, applicable checks and outcomes are recorded manually in
`Task.md`.

## Release and rollback

- Release tags will use semantic versioning after the first runnable system.
- Tags are created only from `main` after release validation.
- Database and configuration migrations require an explicit rollback or
  forward-recovery plan.
- A revert is preferred over rewriting shared history.
- Backup and restore must be verified before a change that risks durable user
  data.

## Remote data policy

The private Git remote stores source code and safe documentation only. It must
not store:

- `.env` files or credentials;
- PostgreSQL data or backups containing user information;
- Ollama models or model caches;
- uploaded documents, embeddings, memories, or conversations;
- browser profiles, cookies, recordings, logs, or generated media;
- machine-specific configuration containing private paths or identifiers.

Git LFS is not a substitute for artifact storage or a secret manager.

## Emergency procedures

If a secret is committed:

1. revoke or rotate it immediately;
2. stop dependent services if active exploitation is possible;
3. notify the repository owner privately;
4. remove it from current code and configuration;
5. assess whether history rewriting is required;
6. document the incident without reproducing the secret.

If user data is committed, restrict repository access, preserve audit evidence,
assess exposure, and coordinate removal before resuming normal development.

## Acceptance criteria

- `main` contains only reviewable, coherent commits.
- Private runtime data is covered by policy and `.gitignore`.
- Every change has acceptance and validation evidence.
- Shared history is not rewritten without explicit coordination.
- CI categories are defined before automation is introduced.

## References

- [Contributing guide](../../CONTRIBUTING.md)
- [Definition of Done](DEFINITION_OF_DONE.md)
- [Configuration and secrets](CONFIGURATION_AND_SECRETS.md)
