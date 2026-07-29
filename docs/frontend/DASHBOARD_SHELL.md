# Dashboard Shell and Health Integration

## Purpose

This document defines the first durable AI-OS dashboard experience: an
accessible responsive shell, source-owned shadcn/ui primitives, semantic design
tokens, and a typed view of the local API's liveness. It establishes navigation
and status conventions without implementing the eventual dashboard modules.

## Architecture

The App Router page remains a React Server Component. It composes a static
application shell with an asynchronous API health panel inside a Suspense
boundary. Only the route error boundary is a Client Component because retrying
requires an event handler.

The health adapter runs exclusively on the server:

```text
Browser request
    │
    ▼
Next.js Server Component
    │ validated loopback URL + bounded fetch
    ▼
FastAPI GET /api/v1/health/live
```

This avoids exposing infrastructure configuration through a `NEXT_PUBLIC_`
variable. `AIOS_DASHBOARD_API_URL` accepts only `http` loopback addresses.
Responses cross a Zod runtime-validation boundary before entering presentation
components. Network, timeout, HTTP, and contract failures become a safe offline
state; raw URLs and response bodies are not rendered.

The page is dynamically rendered so health is evaluated per request rather
than captured during the production build. The API client uses `no-store` and a
short timeout because health is operational state, not durable content.

shadcn/ui is treated as source code. `components.json` records CLI-compatible
generation policy, while reviewed primitives live under `src/components/ui`.
Application components may depend on primitives; primitives do not depend on
application features.

## Folder Structure

```text
apps/dashboard/
├── components.json
└── src/
    ├── app/
    │   ├── error.tsx
    │   ├── loading.tsx
    │   └── page.tsx
    ├── components/
    │   ├── app-shell.tsx
    │   ├── health/
    │   │   ├── api-health-panel.tsx
    │   │   └── health-status-card.tsx
    │   └── ui/
    │       ├── badge.tsx
    │       ├── button.tsx
    │       └── card.tsx
    ├── config/server.ts
    └── lib/
        ├── api/health.ts
        └── utils.ts
```

Tests remain colocated with the units they verify.

## Dependencies

- `class-variance-authority`, `clsx`, and `tailwind-merge` support composable
  source-owned UI variants.
- `@radix-ui/react-slot` preserves accessible composition for button children.
- `lucide-react` supplies consistent decorative icons.
- `tw-animate-css` supplies motion utilities used by the shadcn foundation.
- `zod` validates environment configuration and API response contracts.
- `axe-core` provides automated component-level accessibility checks in tests.

No browser state manager, query cache, analytics SDK, authentication package,
or full module feature is introduced.

## Implementation Plan

1. Add CLI-compatible shadcn configuration and semantic CSS variables.
2. Add reviewed Badge, Button, and Card primitives plus the `cn` helper.
3. Build a semantic responsive shell with navigation landmarks.
4. Add strict server configuration and a bounded typed health adapter.
5. Stream the health panel with a stable loading skeleton.
6. Add safe offline and route-level error states.
7. Test contracts, configuration, presentation states, navigation, and
   accessibility.
8. Run frozen install, static gates, tests, audit, and production build.

## Step-by-Step Tasks

1. Configure `components.json` for Tailwind v4, CSS variables, RSC, TypeScript,
   aliases, and Lucide.
2. Extend `globals.css` with light/dark semantic tokens, focus treatment,
   responsive layout utilities, and reduced-motion behavior.
3. Implement source-owned UI primitives with typed props.
4. Create an `AppShell` using `header`, `nav`, `main`, and labelled regions.
5. Validate `AIOS_DASHBOARD_API_URL` and prohibit credentials, query strings,
   fragments, HTTPS downgrade ambiguity, and non-loopback hosts.
6. Fetch liveness with an abort timeout and validate its exact public shape.
7. Render loading, online, and offline states without color-only meaning.
8. Add unit, component, integration-style, and axe accessibility tests.

## Acceptance Criteria

- shadcn CLI configuration matches the repository aliases and Tailwind v4.
- UI primitives are source-owned, typed, variant-safe, and independently
  reusable.
- The shell has a skip link, one main landmark, labelled navigation, visible
  focus, responsive behavior, and reduced-motion support.
- The API base URL remains server-only and accepts only explicit loopback HTTP.
- Health fetches have a timeout, disable caching, and validate response shape.
- Loading, online, API-offline, and route-error states are understandable
  without relying only on color.
- Tests cover configuration, health success/failure/contract behavior, shell
  semantics, UI states, retry, and automated accessibility.
- Production dependency audit and build pass.
- Existing Python checks remain green.

## Testing Strategy

Pure tests exercise URL policy and response parsing. Adapter tests inject a
mock fetch implementation and verify method, headers, cache policy, timeout
signal, success, HTTP failure, invalid JSON shape, and transport failure.
Component tests use role- and name-based queries for each state. Axe runs
against the complete shell and route error state.

Async Server Component orchestration is kept thin because current Next.js
guidance recommends end-to-end testing for async Server Components. The
independently tested adapter and synchronous presentation components provide
deterministic coverage until Playwright is added in its owning task.

## Future Improvements

- Collapsible and persisted desktop navigation
- Mobile navigation dialog with focus trapping
- Readiness dependency details after PostgreSQL exists
- Server-Sent Event service status updates
- Theme preference persistence
- Generated TypeScript contracts from OpenAPI
- Playwright keyboard, responsive, and end-to-end API tests
- Per-route authorization and capability-aware navigation

## References

- [shadcn/ui Next.js installation](https://ui.shadcn.com/docs/installation/next)
- [shadcn/ui components.json](https://ui.shadcn.com/docs/components-json)
- [shadcn/ui manual installation](https://ui.shadcn.com/docs/installation/manual)
- [Next.js Server and Client Components](https://nextjs.org/docs/app/getting-started/server-and-client-components)
- [Next.js data fetching](https://nextjs.org/docs/app/getting-started/fetching-data)
- [Next.js testing guide](https://nextjs.org/docs/app/guides/testing)
- [FastAPI foundation](../backend/API_FOUNDATION.md)
- [Network security policy](../security/NETWORK_SECURITY.md)
