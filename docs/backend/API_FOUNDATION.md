# API Foundation

## Purpose

This document defines the first FastAPI vertical slice: service composition,
typed settings, correlation identifiers, structured public errors, and
liveness/readiness endpoints. It establishes transport conventions without
introducing database, AI, memory, workflow, or authentication behavior.

## Architecture

The API is a uv workspace package and deployable composition root:

```text
HTTP request
  → correlation middleware
  → FastAPI route
  → application health service
  → injected readiness checks
  → typed HTTP response
```

Routes translate HTTP only. Health evaluation belongs to an application service.
Readiness dependencies implement a protocol and are injected by `create_app`;
future PostgreSQL and model checks can be added without importing their clients
into routes.

Request-boundary observability now emits sanitized JSON completion or failure
events with the same validated correlation identifier returned to the caller.
Raw Uvicorn access logging is disabled because request targets are unclassified.

### Settings

`ApiSettings` is immutable, validates assignments at construction, uses the
`AIOS_` environment prefix, ignores unrelated process variables, and forbids
unknown constructor fields. Initial settings cover environment, service name,
host, port, and log level. Defaults bind to `127.0.0.1`.

Environment files are not automatically loaded by production code. A future
composition/launcher task may opt into a specific ignored `.env`; tests pass
settings explicitly or control environment variables.

### Correlation IDs

- Request header: `X-Correlation-ID`
- Accepted caller value: canonical UUID
- Invalid, missing, or injection-like value: replaced with UUIDv4
- Response header always contains the selected identifier
- Request state and a context variable expose the identifier internally
- The context variable is reset after every request

Correlation IDs are operational metadata, not authentication or authorization.

### Error envelope

Every handled API error returns:

```json
{
  "error": {
    "code": "stable.machine_code",
    "message": "Safe human-readable summary",
    "correlation_id": "UUID",
    "details": null
  }
}
```

Public errors never include stack traces, internal paths, secrets, or raw
exceptions. Framework HTTP errors and request validation failures are normalized
through registered handlers. Unexpected exceptions are logged later through
the observability foundation and return a generic internal error.

### Health semantics

- `GET /api/v1/health/live` answers whether the API process can serve requests.
  It performs no network, database, model, or disk-intensive work.
- `GET /api/v1/health/ready` evaluates injected required dependencies and
  returns HTTP 200 when all pass or 503 when any fail.
- Readiness checks have stable names and return safe summaries.
- Health responses include service/version metadata and individual readiness
  results but no credentials or connection details.

### OpenAPI

The application declares title, version, descriptions, tagged health routes,
success models, error models, and explicit 503 readiness response. Tests
generate the schema and verify public paths and reusable components.

## Folder structure

```text
apps/api/
├── pyproject.toml
└── src/aios_api/
    ├── __init__.py
    ├── application/health.py
    ├── config.py
    ├── errors.py
    ├── main.py
    ├── middleware/correlation.py
    ├── models.py
    └── routes/health.py
tests/
├── contract/api/test_openapi.py
├── integration/api/test_health.py
└── unit/api/
    ├── test_config.py
    ├── test_correlation.py
    └── test_health_service.py
```

## Dependencies

Runtime dependencies belong to `apps/api`: FastAPI, Pydantic Settings, and
Uvicorn. HTTPX is a root development dependency used by FastAPI/Starlette test
clients. Exact versions are recorded in `uv.lock`.

## Implementation plan

1. Add the API workspace package and locked dependencies.
2. Implement immutable typed settings and response contracts.
3. Implement framework-independent health evaluation interfaces.
4. Implement correlation middleware and normalized error handlers.
5. Compose the FastAPI application and thin health routes.
6. Add unit, integration, and OpenAPI contract tests.

## Step-by-step tasks

1. Define response and readiness models.
2. Implement readiness protocol and aggregate service.
3. Implement validated correlation lifecycle.
4. Register public exception mappings.
5. Wire routes and services in `create_app`.
6. Verify status codes, headers, schemas, settings, failures, and context reset.
7. Run the complete locked Python gate.

## Acceptance criteria

- API construction has no import-time server startup or external connection.
- Settings are typed, immutable, prefixed, and loopback-safe.
- Routes contain no readiness infrastructure logic.
- Correlation IDs are valid UUIDs and appear in errors and response headers.
- Framework 404/422 and application failures use one safe error envelope.
- Liveness is cheap; readiness is injectable and reports 503 on failure.
- OpenAPI exposes documented health contracts.
- All new code passes Ruff, strict mypy, tests, and coverage gates.

## Testing strategy

- Unit-test settings defaults, environment overrides, invalid values, and
  immutability.
- Unit-test health aggregation and exception containment.
- Test generated/reused/rejected correlation identifiers and context cleanup.
- Integration-test live, ready, not-ready, and normalized 404 behavior.
- Contract-test OpenAPI paths, operation identifiers, and response schemas.
- Run coverage over both `aios_core` and `aios_api`.

## Future improvements

- Authentication/session and CSRF boundary
- Database readiness is now available through the injected PostgreSQL adapter;
  automatic production composition remains part of the service lifecycle task.
- Structured logging and resource telemetry
- Rate, body-size, timeout, and security-header middleware
- Generated TypeScript client from the OpenAPI contract

## References

- [System architecture](../architecture/SYSTEM_ARCHITECTURE.md)
- [Network security](../security/NETWORK_SECURITY.md)
- [Engineering standards](../standards/ENGINEERING_STANDARDS.md)
- [Python workspace](../setup/PYTHON_WORKSPACE.md)
