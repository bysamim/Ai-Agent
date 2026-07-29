# Module Boundaries

## Purpose

This document assigns responsibilities and dependency rules. A module owns its
behavior, application interfaces, and schema. Agents consume modules; they do
not become alternate implementations of shared platform capabilities.

## Architecture

### Dependency rules

- `core` may be imported by every backend package and imports no product module.
- Product modules expose explicit public application APIs and events.
- Agents may coordinate capabilities through public ports but may not access
  adapter internals or module-owned tables.
- Infrastructure implements ports declared by application packages.
- Transport layers call application use cases and map errors to protocol
  responses.
- Prompt assets do not contain security or authorization policy.
- Plugins receive only declared extension interfaces and capability grants.
- The dashboard communicates through versioned API contracts.

### Module catalog

| Module | Owns | Does not own | Primary dependencies |
|---|---|---|---|
| Core AI Engine | model capabilities, routing policy, inference requests, structured output | agent identity, document retrieval | core, streaming ports |
| Memory Engine | memory records, scope, scoring, lifecycle, retrieval policy | raw document indexing, chat UI | core, embedding port |
| Prompt Engine | prompt templates, variables, versions, rendering | authorization, model invocation | core |
| Knowledge Base | sources, versions, extraction, chunks, provenance | response generation | core, storage/parser ports |
| RAG Engine | query planning, hybrid retrieval, fusion, context assembly, citations | source parsing | knowledge APIs, embedding/reranker ports |
| Embedding Engine | embedding capability, batching, model metadata, vector normalization | memory policy, document ownership | AI gateway, vector port |
| Agent Framework | agent definitions, registry, capability declarations, run context | generic workflow persistence | AI, prompt, memory, RAG ports |
| Workflow Engine | graph execution, checkpoints, retries, durable job state | agent persona content | core, event stream, persistence ports |
| Automation Engine | tool registry, permissions, approval policy, execution audit | browser implementation details | workflow, policy ports |
| Browser Engine | Playwright sessions, navigation, extraction, snapshots | deciding whether an action is allowed | automation contracts |
| Voice Engine | STT/TTS requests, audio session abstractions | agent reasoning | AI and streaming ports |
| Streaming Engine | typed events, ordering, replay, cancellation signals | workflow business decisions | core, event persistence |
| Dashboard | presentation, user input, local UI state | business rules, direct database access | API contracts |
| Plugin System | manifests, compatibility, discovery, lifecycle, grants | bypassing module contracts | extension APIs |

### Agent catalog

Agent packages contain definitions, domain-specific workflows, prompt
composition, and tool policies:

| Agent | Initial capability composition |
|---|---|
| Personal Assistant | tasks, projects, memory, knowledge, general workflows |
| Programming Assistant | repository tools, code model, documentation retrieval |
| UI/UX Assistant | design knowledge, structured specifications, artifact creation |
| Graphic Design Assistant | visual prompt planning and asset metadata |
| Video Editing Assistant | media planning, transcript and clip workflows |
| Social Media Assistant | content planning, repurposing, guarded publishing tools |
| Research Assistant | retrieval, browser research, citations, research records |
| Documentation Assistant | knowledge, templates, repository documentation tools |
| Business Assistant | project data, analysis workflows, report generation |
| Streaming Assistant | stream plan, live events, moderation, repurposing |
| Automation Assistant | approved tool and browser workflows |
| Learning Assistant | learning plans, memory, spaced review workflows |

Specialized media operations will be added only when their underlying engine
exists. An agent definition must never pretend to provide an unavailable
capability.

### Communication patterns

- **Queries:** synchronous reads through module application APIs.
- **Commands:** explicit requests to mutate state, with idempotency keys for
  retryable external entry points.
- **Domain events:** facts emitted after successful state changes.
- **Streaming events:** ordered user-facing progress and output.
- **Artifacts:** binary or large outputs referenced by storage key and metadata.

Direct cross-module table writes and circular imports are prohibited.

### Extensibility contracts

The plugin system will support versioned extension points for:

- agent definitions;
- model providers;
- document parsers;
- tools and automation actions;
- retrieval strategies and rerankers;
- event consumers;
- dashboard navigation contributions, only after a secure UI extension design.

Plugin compatibility, permissions, configuration schema, and uninstall behavior
must be declared in a manifest. Third-party code sandboxing is a later security
milestone; early plugins are trusted local code and labeled accordingly.

## Folder structure

```text
packages/<module>/
├── domain/          # Framework-free model and policy
├── application/     # Use cases and command/query handlers
├── ports/           # Required external interfaces
├── adapters/        # Optional module-specific implementations
└── public/          # Stable exports and event contracts
```

Not every module needs every directory. Packages export a deliberately small
public surface. Internal modules are not imported across package boundaries.

Agent definitions live under `packages/agents/<agent_name>/` and shared agent
framework behavior lives directly under `packages/agents/`.

## Dependencies

All modules depend on typed language-level contracts. Framework dependencies
belong in adapters and composition layers. Automated import-boundary checks will
be selected during backend bootstrap.

## Implementation plan

Implement shared contracts just before the first consuming vertical slice.
Avoid building speculative abstractions. Once two implementations need the same
behavior, promote a stable contract into the owning module.

## Step-by-step tasks

1. Create the core identifier, clock, result, and domain-event conventions.
2. Define model inference and streaming contracts for chat.
3. Establish persistence transaction and job contracts.
4. Introduce memory and knowledge contracts with their vertical slices.
5. Add agent registration and workflow execution.
6. Add automation capability and approval contracts.
7. Add plugin interfaces only after the first built-in extension is understood.

## Acceptance criteria

- Every capability has one clear owning module.
- Public interfaces do not expose adapter-specific objects.
- No module mutates another module's owned data.
- Agent code composes shared capabilities without copying engine logic.
- New infrastructure providers can implement existing ports.
- Module dependency cycles fail automated checks.

## Testing strategy

- Import-lint tests enforce dependency direction.
- Public contract tests protect compatible behavior.
- Module tests use in-memory fakes at external ports.
- Integration suites are owned by the corresponding adapter.
- Plugin compatibility tests validate manifests and interface versions.

## Future improvements

- Generate dependency diagrams in CI.
- Extract independently scaling modules when profiling supports the cost.
- Add capability negotiation for remote agents and workers.
- Add a sandbox boundary for untrusted plugins.

## References

- [System architecture](SYSTEM_ARCHITECTURE.md)
- [Engineering standards](../standards/ENGINEERING_STANDARDS.md)
