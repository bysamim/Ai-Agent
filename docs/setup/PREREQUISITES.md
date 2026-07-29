# Local Development Prerequisites

## Purpose

This document explains the host tools AI-OS needs, their installation
boundaries, and how to inspect readiness without changing the Mac. Installation
is deliberately split across approved tasks because package managers,
containers, browser binaries, and models affect the host and consume disk.

## Architecture

The host retains macOS-managed Git and Python. Project Python is provisioned by
uv from `.python-version`; Node follows `.node-version`; exact project
dependencies live in committed lockfiles. PostgreSQL runs in a project-scoped
container, while Ollama runs natively for Apple Silicon acceleration.

The prerequisite doctor is read-only. It reports versions and missing tools but
does not install, upgrade, start, stop, or delete anything.

### Current state

Audited on 2026-07-30:

| Tool | Required phase | State |
|---|---|---|
| Git | Current | Apple Git 2.50.1 |
| Repository identity | Current | `Samim Hoque` with GitHub ID-based no-reply email |
| CPython 3.13 | M1-S1-T2 | uv-managed 3.13.14 |
| uv | M1-S1-T2 | 0.12.0, Apple Silicon |
| Homebrew | Optional host package manager | Missing; not required for Python workspace |
| Node.js 24 LTS | M1-S3-T1 | 24.18.1, native Apple Silicon |
| pnpm 10 | M1-S3-T1 | 10.34.5 via Corepack |
| Docker/Compose | M1-S4-T1 | Missing |
| Ollama | Milestone 2 | Missing and intentionally deferred |

The installed macOS Python 3.9.6 is not the project runtime and must not receive
project packages.

Node was installed from the official `node-v24.18.1-darwin-arm64` archive after
its SHA-256 digest was verified against Node.js's published manifest. It resides
in `~/.local/node-v24.18.1`, uses links in `~/.local/bin`, and consumes
approximately 195 MB. Corepack activates the repository-pinned pnpm version.

### Doctor profiles

```text
AIOS_DOCTOR_PROFILE=repository ./scripts/doctor.sh
./scripts/doctor.sh
```

The `repository` profile validates macOS, Git, and committed version pins. The
default `bootstrap` profile additionally checks all Milestone 1 host tools.
Missing prerequisites produce a non-zero exit status and remediation pointer.

### Installation boundaries

- Every host installation requires explicit user approval.
- Use official distribution channels and verify the command immediately before
  execution.
- Do not use `sudo pip`, modify `/usr/bin/python3`, or install project packages
  globally.
- Do not install Ollama, models, Playwright browsers, OCR, or voice packages
  before their owning task.
- Do not start a database or create durable volumes until its configuration,
  ports, credentials, and cleanup behavior are reviewed.
- Installation tasks record exact versions and disk impact after completion.
- Uninstall/rollback instructions accompany each host-changing task.

### Git identity

This repository uses a local, not global, identity:

```text
Samim Hoque
219878537+BySamim@users.noreply.github.com
```

The numeric ID and public name were verified through GitHub's public user
metadata. The ID-based no-reply format protects the private address and remains
stable if the username changes. Existing published commits are not rewritten.

## Folder structure

```text
.python-version               # Python minor policy
.node-version                 # Node major policy
scripts/doctor.sh             # Read-only prerequisite diagnostic
tests/scripts/doctor_test.sh  # Diagnostic behavior checks
docs/setup/                   # Installation and setup documentation
```

Future manifests and lockfiles are created in their owning bootstrap tasks.

## Dependencies

The doctor uses macOS/Bash utilities only and requires no package installation.
Future prerequisites are Node 24, pnpm 10, and a Docker Compose-compatible
runtime. Homebrew remains optional because uv uses its official standalone
distribution.

## Implementation plan

1. Keep the doctor current as each dependency is installed.
2. Install uv and CPython in M1-S1-T2.
3. Install Node/pnpm in M1-S3-T1.
4. Install the approved container runtime in M1-S4-T1.
5. Install Ollama only during the model-gateway milestone.

## Step-by-step tasks

Before every installation:

1. run the doctor and capture current state;
2. verify official source, version, architecture, disk use, and license;
3. request approval for the exact host change;
4. install only the scoped dependency;
5. verify version, path, architecture, and rollback;
6. rerun the doctor and record evidence.

To intentionally roll back the frontend host toolchain, remove only the links
for `node`, `npm`, `npx`, `corepack`, and `pnpm` created in `~/.local/bin`, then
remove only `~/.local/node-v24.18.1`. This does not remove repository code or
the pnpm store. Review the exact paths before any deletion.

## Acceptance criteria

- Repository pins declare Python 3.13 and Node 24.
- The doctor is non-mutating and returns meaningful exit status.
- The repository-only profile passes without additional tools.
- Missing bootstrap tools are clearly reported.
- System Python remains untouched.
- Git uses the verified repository-local no-reply identity.
- Node 24 and pnpm 10 are native, version-pinned, and user-local.
- Deferred container, model, browser, OCR, and voice dependencies remain
  uninstalled.

## Testing strategy

- Run the doctor test using the actual current host state.
- Verify the repository profile succeeds.
- Accept either ready or not-ready bootstrap state while checking its matching
  message and exit status.
- Verify an unknown profile fails.
- Run Shell syntax and whitespace checks.

## Future improvements

- Machine-readable JSON doctor output
- Disk, memory-pressure, port, and container health checks
- Architecture-aware installation verification
- A signed bootstrap package or managed workstation profile

## References

- [Bootstrap specification](../bootstrap/BOOTSTRAP_SPECIFICATION.md)
- [GitHub commit email guidance](https://docs.github.com/en/account-and-profile/how-tos/email-preferences/setting-your-commit-email-address)
- [Resource budget](../operations/RESOURCE_BUDGET.md)
- [Dashboard workspace](../frontend/DASHBOARD_WORKSPACE.md)
