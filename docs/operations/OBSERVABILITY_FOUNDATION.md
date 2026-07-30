# Structured Observability Foundation

## Purpose

This document defines the first shared observability contract for AI-OS:
machine-readable logs, mandatory redaction, correlation propagation, safe build
metadata, dependency diagnostics, and resource telemetry interfaces. The design
supports local operations now and future telemetry exporters without changing
application or domain code.

## Architecture

Observability is a dedicated `aios-observability` infrastructure package using
Python's standard logging boundary. Services emit named events and explicitly
allowlisted fields through a small API. A JSON formatter owns timestamps,
levels, service identity, correlation IDs, sanitization, and serialization.

```text
API middleware ─────────┐
Worker lifecycle ───────┼── log_event() ── redactor ── JSON formatter ── stderr
Database readiness ─────┘

BuildMetadata ── safe service/version/runtime/revision fields
ResourceTelemetry ── protocol + bounded value objects (no exporter yet)
```

One JSON object is emitted per line with UTF-8 encoding. Required fields are:

| Field | Meaning |
|---|---|
| `timestamp` | UTC RFC 3339 timestamp |
| `level` | normalized logging severity |
| `service` | validated stable service name |
| `event` | stable dotted event name |
| `message` | optional bounded safe summary |
| `correlation_id` | validated request/run identifier when available |
| `outcome` | stable result category when applicable |
| `duration_ms` | non-negative boundary latency when applicable |
| `details` | sanitized structured event metadata |

Tracebacks are never serialized into routine JSON logs. Expected failures emit
safe outcome categories. Unexpected failures may set an allowlisted exception
type, but never exception text, arguments, local variables, or stack frames.
Uvicorn's raw access log is disabled because it includes unclassified request
targets. Framework lifecycle records propagate through the managed JSON
formatter instead of using Uvicorn's colored plaintext configuration.

### Redaction

All structured details pass through the sanitizer. Keys matching credential,
authorization, cookie, token, password, secret, prompt, document-content, or
connection-URL classes are replaced with `[REDACTED]`, case-insensitively.
Nested mappings and sequences are sanitized recursively with bounded depth,
collection size, key length, and string length. Unsupported objects become
their type name rather than calling potentially sensitive `repr`.

Callers must still use allowlists. Redaction is defense in depth, not
authorization to send prompts, documents, credentials, environment mappings,
request bodies, SQL parameters, or raw exceptions to logging.

### Correlation

The API middleware binds its validated request correlation identifier to the
shared logging context for the request lifetime. Request completion and failure
events therefore use the same ID returned in the response header. Worker
processes use their UUID instance identifier as the lifecycle correlation
identifier until durable job correlation is introduced.

### Safe build metadata

Build metadata contains only service name, semantic service version, Python
runtime, operating-system family, machine architecture, and an optional
validated source revision supplied by `AIOS_BUILD_REVISION`. It excludes host
names, user names, paths, environment dumps, branch names, remotes, and dirty
diffs. The revision accepts only 7–64 lowercase hexadecimal characters.

### Resource telemetry

The initial interface describes timestamped process RSS, CPU time, thread count,
and file-descriptor count, plus system memory pressure and swap fields when a
future platform adapter can measure them reliably. Values are non-negative and
carry explicit units. This task defines contracts and a safe unavailable sample;
the target-Mac benchmark task selects and validates a collector before metrics
are used for policy or performance claims.

## Folder Structure

```text
infrastructure/observability/
├── pyproject.toml
└── src/aios_observability/
    ├── __init__.py
    ├── build.py
    ├── context.py
    ├── events.py
    ├── logging.py
    ├── redaction.py
    └── telemetry.py
apps/api/src/aios_api/middleware/
└── observability.py
tests/unit/observability/
```

## Dependencies

The foundation uses the Python standard library only. API integration uses the
existing Starlette/FastAPI middleware boundary. No OpenTelemetry collector,
cloud SDK, log shipper, metrics database, tracing backend, or process-inspection
dependency is introduced.

Exact workspace linkage remains recorded in `uv.lock`.

## Implementation Plan

1. Add the isolated observability workspace package.
2. Define typed event, build, correlation, and telemetry value objects.
3. Implement bounded recursive redaction.
4. Implement deterministic single-line JSON formatting and configuration.
5. Instrument API request completion/failure with correlation and latency.
6. Instrument worker start/stop outcomes with safe lifecycle context.
7. Instrument database readiness outcomes without connection details.
8. Add unit and integration tests for schema, redaction, propagation, failure
   safety, duration, and duplicate-handler prevention.

## Step-by-Step Tasks

1. Configure each process once with its validated service and log level.
2. Emit only stable dotted event names and allowlisted structured details.
3. Bind correlation context at request or work boundaries and always reset it.
4. Categorize outcomes without logging raw errors or input data.
5. Validate captured JSON lines in tests.
6. Keep resource measurements disabled until the benchmark collector is
   validated on the target Mac.

## Acceptance Criteria

- Logs are deterministic single-line JSON written to stderr.
- Required schema fields are stable and UTC timestamps are parseable.
- Service, event, correlation, outcome, and duration values are validated.
- Sensitive keys and nested values are redacted before serialization.
- Long or deeply nested values are bounded.
- Unsupported objects cannot leak through `repr`.
- API completion/failure logs share the response correlation identifier.
- Worker start/stop logs use safe build and run metadata.
- Database readiness logs expose outcome and latency but no URL or exception.
- Repeated logging configuration does not duplicate handlers.
- Build metadata excludes local identity and filesystem information.
- Resource telemetry is typed, unit-explicit, and makes no unmeasured claim.
- Tests retain 95% or better statement and branch coverage.

## Testing Strategy

- Unit-test every redaction key class, nesting, bounds, unsupported types, and
  input immutability.
- Unit-test JSON schema, timestamps, field omission, handler replacement, and
  serialization fallback.
- Unit-test correlation binding and reset across async tasks.
- Unit-test build revision validation and safe field allowlists.
- Unit-test telemetry value validation and unavailable samples.
- Integration-test API success and unexpected failure events.
- Test worker lifecycle events and database readiness success/failure without
  exposing private exception content.
- Run all existing backend, frontend, database configuration, and production
  build gates.

## Future Improvements

- Validated macOS process and memory-pressure collector
- Prometheus or OpenTelemetry exporter behind the telemetry protocol
- Trace/span propagation for jobs, workflows, models, and browser actions
- Size/age log rotation and local retention enforcement
- Tamper-evident audit events separated from operational logs
- Dashboard diagnostics and resource charts
- Slow database query events without SQL values
- Cardinality budgets and sampling policies

## References

- [Engineering standards](../standards/ENGINEERING_STANDARDS.md)
- [Configuration and secrets](../standards/CONFIGURATION_AND_SECRETS.md)
- [Resource budget](RESOURCE_BUDGET.md)
- [Threat model](../security/THREAT_MODEL.md)
- [Network security](../security/NETWORK_SECURITY.md)
- [Python logging cookbook](https://docs.python.org/3/howto/logging-cookbook.html)
- [Python logging handlers](https://docs.python.org/3/library/logging.handlers.html)
