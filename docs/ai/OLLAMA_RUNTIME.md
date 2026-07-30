# Ollama Runtime

## Purpose

Provide the local inference process used by V1 without installing a model or
coupling application code to Ollama-specific types.

## Architecture

Ollama `v0.30.8` is installed from the official `ollama-darwin.tgz` release
asset into `~/.local/ollama-v0.30.8`. A stable `~/.local/bin/ollama` symlink
points to its CLI. Project scripts run it on demand at `127.0.0.1:11434`.

The service does not start at login, expose a LAN address, or download a model
as part of this task. PID and log files live under ignored `.runtime/ollama/`.

## Folder structure

```text
.ollama-version
scripts/ollama/
├── common.sh
├── start.sh
├── status.sh
├── stop.sh
└── verify.sh
tests/ollama/configuration_test.sh
```

## Dependencies

- macOS 14 or newer on Apple Silicon
- Ollama `v0.30.8`
- `curl`, `lsof`, and the standard macOS shell tools

Official asset:
`https://github.com/ollama/ollama/releases/download/v0.30.8/ollama-darwin.tgz`

SHA-256:
`52acbca4e89c53db9abc586a22b5633fd101db293177264b9a0fe5d64a42a064`

## Implementation plan

Pin and verify the official archive, install it in user-owned storage, expose a
stable CLI path, and provide idempotent lifecycle and diagnostics commands.

## Step-by-step tasks

1. Download the pinned archive from the official GitHub release.
2. Verify its SHA-256 before extraction.
3. Install it under `~/.local` and create the CLI symlink.
4. Start the server through `make ollama-start`.
5. Validate version, loopback binding, and the local API.
6. Stop it through `make ollama-stop`.

## Acceptance criteria

- The installed CLI reports the pinned version.
- The server listens only on `127.0.0.1:11434`.
- `/api/version` responds and no model is downloaded.
- Start and stop are repeatable and do not terminate unrelated processes.
- Configuration and repository quality tests pass.

## Testing strategy

Static tests enforce the pin, loopback address, safe PID handling, and absence
of model-pull commands. Runtime verification queries the version and model-list
endpoints. Model inference is tested only after model selection.

## Future improvements

Add a benchmarked Qwen model, application adapter, configurable model storage,
and opt-in live inference tests.

## References

- [Ollama on macOS](https://docs.ollama.com/macos)
- [Ollama FAQ](https://docs.ollama.com/faq)
- [Ollama v0.30.8 release](https://github.com/ollama/ollama/releases/tag/v0.30.8)
