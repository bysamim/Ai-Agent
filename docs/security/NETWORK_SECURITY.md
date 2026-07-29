# Local Network Security and Service Boundaries

## Purpose

This policy defines how AI-OS processes communicate locally and how future
network access is granted. Local-first does not mean automatically trusted:
other processes, browser content, containers, and network peers remain separate
trust zones.

## Architecture

### Default exposure

- User-facing API and dashboard bind to loopback only.
- PostgreSQL publishes no LAN-accessible port and accepts only the required
  application identities.
- Ollama is reachable only from approved local processes.
- Worker control surfaces are not exposed to the browser or LAN.
- Development diagnostics bind to loopback and require the same safe-data rules
  as production logs.
- IPv4 and IPv6 bindings are configured deliberately; `127.0.0.1` protection
  must not accidentally leave an unrestricted `::` listener.

No service binds to `0.0.0.0`, `::`, a LAN address, a tunnel, or a public
interface by default.

### Trust zones

| Zone | Trust | Allowed communication |
|---|---|---|
| User browser/UI | User-controlled but web content may be hostile | Dashboard/API only |
| API | Authenticates requests and applies policy | Database, worker coordination, approved adapters |
| Worker | Runs bounded jobs and tools | Database, Ollama, artifact store, policy-approved egress |
| Database | Highly trusted durable data | API/worker identities only |
| Ollama/model | Output is untrusted | Model gateway only |
| Playwright session | Hostile web zone | Policy-approved destinations, no local network |
| Containers | Separate process/network zone | Explicit service routes only |
| Future remote provider | External untrusted dependency | TLS, minimum data, provider adapter |

### Browser-to-API boundary

- Use an explicit origin allowlist, not wildcard CORS.
- Mutating requests require authenticated session and CSRF protection when
  cookie authentication is used.
- Session cookies will be `HttpOnly`, `SameSite`, and `Secure` whenever HTTPS is
  active.
- Streaming connections are authorized and scoped to the owning run.
- Request bodies, uploads, and headers have size and time limits.
- Public errors contain correlation IDs but no stack traces or private paths.

The initial single-user local deployment still requires an application session
boundary so a malicious website cannot silently call local agent endpoints.

### Service identities

API, worker, migration, and backup operations use separate database roles where
practical. The dashboard never receives database or Ollama credentials.
Background jobs carry an authenticated principal and scope; being claimed by a
worker does not expand their authority.

Secrets are injected according to the configuration policy and never placed in
URLs, source, browser bundles, or logs.

### Egress policy

- Core chat and local knowledge require no internet access.
- A capability declares whether egress is needed and allowed destinations.
- Browser navigation validates scheme, hostname, port, DNS resolution, redirect
  targets, and resolved address before access.
- Loopback, private, link-local, multicast, metadata-service, file, custom, and
  unsupported schemes are denied to web tools unless a dedicated adapter has an
  explicit requirement.
- Redirects and DNS rebinding are revalidated.
- Sensitive content is not sent to any external provider without an installed
  provider, clear data policy, and user authorization.

### Remote access

Remote/LAN access is a future deployment profile, not a configuration toggle to
bind publicly. It requires an approved RFC covering:

- TLS termination and certificate lifecycle;
- strong authentication, session expiry, and rate limiting;
- firewall rules or a private overlay network;
- device enrollment and revocation;
- origin policy and secure cookies;
- audit, monitoring, backup, and incident response;
- explicit data exposure and threat-model updates.

Port forwarding or tunneling a local development server is prohibited as a
production access method.

### Container networking

- Use an internal network for database and worker dependencies.
- Publish only ports required by the host UI/API profile.
- Pin images and avoid privileged containers, host networking, Docker socket
  mounts, and broad host filesystem mounts.
- Use read-only filesystems and non-root users where supported.
- Health checks must not contain credentials or expensive model inference.

## Folder structure

```text
config/network-profiles/       # Safe committed policy profiles
deployment/                    # Container networks and port declarations
infrastructure/network/        # Destination-policy and transport adapters
packages/core/security/        # Origins, destinations, and scopes
tests/security/network/        # CORS, CSRF, SSRF, binding, and egress tests
```

## Dependencies

Implementation will use FastAPI/ASGI security middleware, browser security
features, PostgreSQL roles, container network controls, TLS libraries, and
well-maintained URL/IP parsing. Dependencies will be pinned during bootstrap.

## Implementation plan

1. Define typed bind addresses, origins, and environment profiles.
2. Add session, CSRF, request-limit, and security-header middleware.
3. Create distinct database roles and internal container networking.
4. Implement the egress destination policy before browser automation.
5. Add automated listener, CORS, CSRF, SSRF, and redirect tests.
6. Require an RFC before enabling any remote access profile.

## Step-by-step tasks

For each networked adapter:

1. document caller, destination, protocol, data, credentials, and trust;
2. define allow/deny behavior and safe defaults;
3. implement resolution and redirect validation;
4. apply timeout, response-size, concurrency, and cancellation limits;
5. add audit metadata without sensitive payloads;
6. test hostile origins, addresses, redirects, and dependency failure.

## Acceptance criteria

- Default listeners are reachable only from the local machine.
- A hostile website cannot perform authenticated local mutations.
- Browser tools cannot reach local/private network services by default.
- Database, worker, and Ollama surfaces are not exposed to the LAN.
- Containers use least-privilege networks and mounts.
- Remote access cannot be enabled without a reviewed deployment design.

## Testing strategy

- Enumerate listening ports in integration and release checks.
- Test IPv4/IPv6 bindings, CORS, CSRF, session ownership, and stream access.
- Test loopback/private/link-local/IPv6/DNS-rebinding/redirect SSRF cases.
- Verify container port publication and database roles.
- Test egress denial, timeouts, oversized responses, and cancellation.
- Run a remote-access threat review before any LAN/cloud profile ships.

## Future improvements

- Private overlay-network access with device identity
- Mutual TLS for extracted workers
- OS firewall automation with explicit user consent
- Network egress proxy and per-capability traffic audit

## References

- [Threat model](THREAT_MODEL.md)
- [Configuration and secrets](../standards/CONFIGURATION_AND_SECRETS.md)
- [System architecture](../architecture/SYSTEM_ARCHITECTURE.md)
