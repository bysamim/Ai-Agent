# Dashboard Workspace Foundation

## Purpose

This document defines the reproducible frontend workspace for the local AI-OS
dashboard. The task establishes a production-grade build and test boundary; it
does not implement dashboard features, API integration, or the final design
system.

## Architecture

The dashboard is an independently deployable Next.js application inside the
repository's pnpm workspace. It uses the App Router and React Server Components
by default. Client components must be introduced only where browser state or
effects are required.

The root workspace owns package-manager selection and stable quality commands.
The application owns framework configuration, source code, unit/component
tests, and browser-facing styles. Backend and frontend dependency graphs remain
separate, while both are validated from the repository root.

Key decisions:

- Node.js 24 LTS is installed as a user-local, native arm64 runtime.
- Corepack activates the exact pnpm version declared by `packageManager`.
- Exact transitive resolutions are committed in `pnpm-lock.yaml`.
- TypeScript uses strict checks plus indexed-access and optional-property
  safety.
- Tailwind CSS is compiled through its PostCSS integration.
- Vitest and Testing Library verify behavior in a jsdom environment.
- ESLint applies Next.js Core Web Vitals and TypeScript rules.
- Prettier is the single formatting authority for frontend files.

## Folder Structure

```text
package.json                         # Workspace commands and toolchain policy
pnpm-workspace.yaml                  # JavaScript workspace membership
pnpm-lock.yaml                       # Exact dependency resolution
apps/dashboard/
├── package.json                     # Dashboard dependencies and commands
├── next.config.ts                   # Next.js runtime/build configuration
├── postcss.config.mjs               # Tailwind PostCSS plugin
├── eslint.config.mjs                # Next.js lint rules
├── prettier.config.mjs              # Formatting and class ordering
├── tsconfig.json                    # Strict compiler configuration
├── vitest.config.ts                 # Test and coverage configuration
└── src/
    ├── app/
    │   ├── globals.css
    │   ├── layout.tsx
    │   ├── page.test.tsx
    │   └── page.tsx
    └── test/setup.ts
```

## Dependencies

Runtime dependencies are Next.js 16.2.12, React 19.2.8, and React DOM 19.2.8.
Development dependencies provide TypeScript 6, Tailwind CSS, PostCSS, ESLint 9,
Prettier, Vitest, V8 coverage, jsdom, and Testing Library. The lockfile is the
authority for all transitive versions.

Root overrides raise Next.js's transitive PostCSS and Sharp versions to patched
releases because the upstream framework constraints resolve versions affected
by published high-severity advisories. Production audit and build gates verify
that the overrides remain secure and compatible.

No shadcn/ui, icon library, state manager, API client, analytics SDK, browser
binary, or cloud dependency is introduced in this foundation task.

## Implementation Plan

1. Install and verify native Node.js 24 and pnpm 10.
2. Define the root pnpm workspace and stable commands.
3. Create the isolated Next.js dashboard package.
4. Configure strict compilation, linting, formatting, styling, and testing.
5. Add a minimal accessible page and behavior-focused smoke test.
6. generate and commit the frozen dependency lock.
7. Validate install, format, lint, types, tests, coverage, and production build.

## Step-by-Step Tasks

From the repository root:

```text
pnpm install --frozen-lockfile
pnpm format:check
pnpm lint
pnpm typecheck
pnpm test:coverage
pnpm build
```

Use `pnpm dev` for local development. The development server is a local
developer process; it is not a production deployment or background service.

Host rollback, if intentionally requested:

1. remove only the user-local `node`, `npm`, `npx`, `corepack`, and `pnpm`
   links created in `~/.local/bin`;
2. remove only `~/.local/node-v24.18.1`;
3. preserve repository manifests and lockfiles unless separately reverting the
   Git commit.

## Acceptance Criteria

- Node reports major version 24 and native arm64 architecture.
- pnpm reports exact version 10.34.5.
- A frozen install succeeds from the committed lockfile.
- The dashboard uses App Router and has no Pages Router.
- TypeScript, ESLint, Prettier, Tailwind, Vitest, and Testing Library are
  configured and executable.
- The initial page has one semantic main landmark and a descriptive heading.
- Unit/component tests pass with at least 95% statement and branch coverage.
- A production Next.js build succeeds.
- Backend checks remain green.

## Testing Strategy

Component tests render public behavior rather than inspecting implementation
details. The initial test verifies the page's main landmark, heading, status,
and descriptive copy. Vitest enforces global statement, branch, function, and
line thresholds. Static gates cover formatting, framework lint rules, strict
TypeScript checks, and the production compiler.

Later tasks add accessibility automation, API contract integration, and
end-to-end browser tests when their corresponding capabilities exist.

## Future Improvements

- shadcn/ui primitives and semantic design tokens
- Responsive navigation and dashboard application shell
- Typed API health client with loading and error states
- Automated accessibility checks
- Playwright end-to-end coverage
- Bundle-size and performance budgets
- Content Security Policy and production response headers

## References

- [Next.js installation](https://nextjs.org/docs/app/getting-started/installation)
- [Next.js project structure](https://nextjs.org/docs/app/getting-started/project-structure)
- [Next.js CSS and Tailwind](https://nextjs.org/docs/app/getting-started/css)
- [Node.js releases](https://nodejs.org/en/about/previous-releases)
- [Corepack documentation](https://nodejs.org/api/corepack.html)
- [pnpm workspaces](https://pnpm.io/workspaces)
- [Vitest guide](https://vitest.dev/guide/)
- [Testing Library guiding principles](https://testing-library.com/docs/guiding-principles)
