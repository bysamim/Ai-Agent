# Product Requirements

## Purpose

The Local AI Operating System (AI-OS) is a private, extensible platform that
acts as a personal digital employee. It coordinates models, memory, knowledge,
agents, tools, and workflows while keeping data and inference local whenever
practical.

The primary user is a single owner operating the system on a MacBook Air M1
with 16 GB RAM and 512 GB storage. Multi-user and cloud operation are future
deployment modes, not assumptions embedded in the domain model.

## Product principles

1. **Local first, not local only.** Core features must work without a cloud
   dependency. Remote providers may later be installed as explicit adapters.
2. **User-controlled action.** Read operations may be autonomous within granted
   scope. Destructive, financial, publishing, or externally visible actions
   require policy evaluation and, by default, confirmation.
3. **Capabilities before personas.** Agents compose shared capabilities. They
   must not duplicate retrieval, memory, browser, or model code.
4. **Inspectable execution.** Every agent run exposes status, inputs, tool
   calls, approvals, outputs, errors, and timing.
5. **Durable knowledge with lifecycle controls.** Stored information has a
   source, scope, retention policy, and deletion path.
6. **Resource-aware defaults.** The system remains responsive under the target
   hardware constraints and degrades deliberately when capacity is limited.

## Functional requirements

### Interaction and dashboard

- Provide chat with token streaming, cancellation, retry, and conversation
  history.
- Provide views for tasks, projects, agents, documents, memory, automation,
  streaming, analytics, settings, logs, and monitoring.
- Surface workflow progress and approval requests in real time.
- Make model, agent, project, and knowledge scope visible for each interaction.

### AI and agents

- Support Ollama-hosted Qwen-family chat and coding models through a
  provider-neutral model gateway.
- Support structured output, tool calling, context budgeting, retries, and
  inference cancellation.
- Register agents using versioned definitions and declared capabilities.
- Initially design for personal assistant, programming, UI/UX, graphic design,
  video editing, social media, research, documentation, business, streaming,
  automation, and learning agents.
- Allow future agents to be installed without modifying the core orchestration
  engine.

### Knowledge and RAG

- Ingest PDF, Word, Excel, image, Markdown, and plain-text sources.
- Preserve source metadata, extraction provenance, checksums, and page or
  section references.
- Chunk and embed documents with versioned strategies.
- Support metadata filtering, vector retrieval, keyword retrieval, fusion,
  optional reranking, and cited responses.
- Re-index documents without duplicating logical sources.

### Memory

- Support transient working context, conversation history, durable semantic
  memory, project memory, document memory, and user preferences.
- Score memories by relevance, importance, recency, confidence, and scope.
- Prevent untrusted model output from silently becoming durable fact.
- Support review, correction, expiry, consolidation, and deletion.
- Keep memory records linked to their provenance and originating interaction.

### Workflows and automation

- Model multi-step workflows as resumable, observable state machines.
- Support scheduled, event-driven, and user-triggered workflows.
- Provide Playwright browser control through isolated browser sessions.
- Enforce capability permissions, domain allowlists, timeouts, and approval
  checkpoints.
- Store execution attempts and make retries idempotent where possible.

### Streaming and content

- Support stream planning, live talking points, Q&A, moderation policy hooks,
  clip proposals, thumbnail ideas, titles, descriptions, hashtags, analytics,
  and content repurposing.
- Keep OBS control and live-platform integrations behind future adapters.
- Clearly distinguish generated suggestions from actions published externally.

### Voice

- Reserve interfaces for Whisper-compatible speech-to-text and Piper-compatible
  text-to-speech.
- Treat voice as an optional process so it does not consume memory when unused.
- Support streaming audio events in a later milestone without changing agent
  contracts.

### Operations

- Provide structured logs, health and readiness checks, workflow status,
  resource telemetry, and diagnostic export.
- Support backup, restore, data export, and complete deletion.
- Use migrations for all durable schema changes.

## Non-functional requirements

### Performance and resource budgets

- Interactive API operations should acknowledge within 250 ms when no inference
  or external tool is required.
- Streaming must emit status before long-running model or tool work begins.
- Only one heavyweight local generation model is active by default.
- Model loading, embedding, reranking, OCR, and browser tasks use bounded
  concurrency.
- Idle optional services may unload or stop.
- Context length and retrieved evidence are budgeted per request.
- Disk-consuming artifacts have configurable retention limits.

Performance targets are validated on the target Mac and refined after baseline
measurements; they are not guarantees for every model size.

### Reliability

- A failed inference or tool call must not corrupt workflow, memory, or document
  state.
- Durable jobs must record attempts and support safe retry.
- Database writes that represent one business operation are transactional.
- Shutdown drains or checkpoints accepted work within a configured grace period.

### Security and privacy

- Bind local services to loopback by default.
- Store secrets outside source control and redact them from logs.
- Validate uploaded file type, size, and parsing limits.
- Apply least privilege to agent capabilities and plugins.
- Record audit events for approvals and externally visible actions.
- Prevent retrieved documents and web content from overriding system policy.

### Maintainability

- Domain and application layers must not import FastAPI, SQLAlchemy, LangGraph,
  Ollama, Playwright, or framework-specific UI code.
- Public Python and TypeScript interfaces are typed.
- Module contracts and architecture decisions are documented.
- Each feature includes unit tests and appropriate integration tests.

### Accessibility and usability

- Dashboard flows target WCAG 2.2 AA.
- Keyboard operation, meaningful focus states, and non-color status indicators
  are required.
- Long-running actions show progress, cancellation, and recovery options.

## Architecture

The product uses a modular monolith for its first production deployment:
separate frontend, API, and worker processes share versioned domain packages and
a PostgreSQL database. Internal modules communicate through application
interfaces and durable events, not through implicit database access.

This delivers process isolation where it matters while avoiding the operating
cost of microservices on a 16 GB laptop. The same ports permit later extraction
of remote workers or managed providers.

See [System Architecture](../architecture/SYSTEM_ARCHITECTURE.md).

## Folder structure

The target layout separates deployable applications (`apps`), reusable business
packages (`packages`), infrastructure adapters (`infrastructure`), operational
configuration, deployment assets, tests, and documentation. The authoritative
layout and dependency direction are specified in
[Module Boundaries](../architecture/MODULE_BOUNDARIES.md).

## Dependencies

The initial dependency families are:

- Python, FastAPI, Pydantic, SQLAlchemy, Alembic, LangGraph
- PostgreSQL and pgvector
- Ollama and local chat/embedding models
- Next.js, React, TypeScript, Tailwind CSS, shadcn/ui
- Playwright for explicitly granted browser workflows
- pytest and frontend unit/end-to-end test tooling
- Docker for reproducible infrastructure, while native local processes remain a
  supported development profile

Exact versions and lockfiles will be selected in a dedicated bootstrap task.

## Implementation plan

Delivery proceeds through architecture foundation, repository bootstrap, core
platform, model gateway, streaming chat, memory, knowledge/RAG, agent workflows,
automation, dashboard expansion, streaming, voice, and production hardening.
Each milestone has an exit gate and requires approval before work begins.

## Step-by-step tasks

1. Establish governance, configuration, and repository standards.
2. Create typed backend and frontend skeletons with health checks.
3. Add PostgreSQL, migrations, and infrastructure health.
4. Implement the model gateway and local inference profile.
5. Deliver streaming conversation before adding specialized agents.
6. Add durable memory and then document-backed retrieval.
7. Introduce agent and workflow registries with one vertical slice.
8. Add automation behind permissions and approval controls.
9. Expand dashboard, streaming, and voice capabilities incrementally.
10. Complete performance, security, backup, and release validation.

## Acceptance criteria

- The system can operate locally with no mandatory cloud account.
- Agent capabilities are pluggable and governed by explicit permissions.
- Responses can stream and be cancelled.
- Durable memory and knowledge are searchable, attributable, and deletable.
- Browser workflows are isolated, observable, and approval-aware.
- All dashboard areas have defined ownership and APIs.
- Resource budgets are measured on the target machine.
- Backup and restore are tested before production designation.

## Testing strategy

- Unit tests verify domain policies and application use cases.
- Contract tests verify ports and adapters.
- Integration tests use real PostgreSQL/pgvector and controlled Ollama fixtures.
- End-to-end tests cover critical dashboard-to-worker workflows.
- Evaluation datasets measure retrieval relevance, citation fidelity, memory
  selection, and structured-output validity.
- Security tests cover file ingestion, permissions, prompt injection boundaries,
  secret redaction, and unsafe action confirmation.
- Performance tests capture time to first token, tokens per second, retrieval
  latency, memory use, and background-job impact.

## Future improvements

- Remote GPU workers and provider routing
- Multi-device synchronization
- Multi-user tenancy and role-based access control
- Sandboxed third-party plugin marketplace
- Mobile and native menu-bar clients
- Federated search across external knowledge providers

## References

- [System architecture](../architecture/SYSTEM_ARCHITECTURE.md)
- [Technology decisions](../architecture/TECHNOLOGY_DECISIONS.md)
- [Engineering standards](../standards/ENGINEERING_STANDARDS.md)
- [Master roadmap](../roadmap/MASTER_ROADMAP.md)
