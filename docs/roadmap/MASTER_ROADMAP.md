# Master Roadmap

> **Paused on 2026-07-30.** The reduced [V1 delivery plan](V1_PLAN.md) is the
> active scope. Milestones 3 and later below are historical direction only and
> are not approved work.

## Purpose

This roadmap delivers AI-OS as a sequence of production-quality vertical slices.
It is directional beyond the active milestone. Scope is refined using measured
results, and the next milestone starts only with explicit approval.

## Architecture

The delivery order establishes platform contracts before advanced personas:

```text
Foundation → Core platform → Local inference → Streaming chat
           → Memory → Knowledge/RAG → Agents/workflows
           → Automation → Dashboard expansion
           → Streaming capabilities → Voice → Hardening
```

Every milestone must leave the repository working, tested, documented, and
recoverable. Features are integrated through module ports defined in the system
architecture.

## Folder structure

Roadmap and sprint records live under `docs/roadmap/`. Active session-sized work
is tracked in `Task.md`. Detailed milestone plans will be created immediately
before the milestone, avoiding stale speculative task documents.

## Dependencies

Milestones depend on earlier contracts and evidence:

- Core platform depends on repository governance and toolchain selection.
- Inference depends on configuration, observability, and health foundations.
- Memory and RAG depend on database and model gateway contracts.
- Agents depend on prompts, memory, RAG, workflows, and streaming.
- Automation depends on agent/workflow identity, approvals, and audit.
- Voice and live streaming depend on stable event and resource management.

## Implementation plan

### Milestone 0 — Architecture and engineering foundation

**Outcome:** Approved product scope, architecture, repository governance, local
resource plan, and executable delivery standards.

**Sprints:**

1. Product and architecture blueprint
2. Repository governance and decision records
3. Local resource, security, and data lifecycle plans
4. Bootstrap specification and milestone exit review

**Exit gate:** Architecture and standards are internally consistent; open
decisions are documented; the Milestone 1 task list is approved.

### Milestone 1 — Repository and core platform

**Status:** Complete and accepted on 2026-07-30.

**Outcome:** Reproducible backend/frontend workspace with configuration,
quality tooling, health checks, PostgreSQL, migrations, and observability.

**Sprints:**

1. Git and monorepo bootstrap
2. Python backend skeleton and quality gates
3. Next.js dashboard skeleton and design foundation
4. PostgreSQL/pgvector and migration foundation
5. Local development orchestration and CI-equivalent checks

**Exit gate:** A new checkout can be configured and validated from documented
commands; health and readiness states are visible; all quality gates pass.

**Evidence:** [Milestone 1 exit review](MILESTONE_1_EXIT_REVIEW.md)

### Milestone 2 — Local model gateway and streaming conversation

**Outcome:** A complete chat vertical slice through the dashboard, API, Ollama,
durable conversation history, and typed event stream.

**Sprints:**

1. Model capability contracts and deterministic fake
2. Ollama adapter and hardware benchmark
3. Conversation domain and persistence
4. SSE event stream, reconnect, cancellation, and error handling
5. Chat dashboard and end-to-end validation

**Exit gate:** Local chat streams reliably, survives controlled failures, and
meets the selected target-machine resource profile.

### Milestone 3 — Memory engine

**Outcome:** Scoped, attributable, user-controllable short- and long-term
memory integrated with conversation.

**Sprints:**

1. Memory domain, storage, and lifecycle
2. Candidate extraction and confirmation policy
3. Semantic retrieval and scoring
4. Preference/project/conversation scopes
5. Review, edit, expiry, cleanup, and evaluation

**Exit gate:** Memory selection meets evaluation thresholds and users can
inspect, correct, export, and delete stored memories.

### Milestone 4 — Knowledge base and RAG

**Outcome:** Versioned document ingestion and cited hybrid retrieval.

**Sprints:**

1. Artifact storage and source registry
2. Markdown/text and PDF ingestion
3. Word, Excel, image, and OCR adapters
4. Chunking, embeddings, and pgvector indexing
5. Hybrid retrieval, reranking interface, and context budgeting
6. Citation validation, re-indexing, and evaluation dashboard

**Exit gate:** Supported documents ingest safely, cited answers trace to source
locations, and retrieval meets a pinned evaluation threshold.

### Milestone 5 — Agent and workflow framework

**Outcome:** Versioned, observable, resumable agents using shared capabilities.

**Sprints:**

1. Prompt engine and prompt version registry
2. Agent definition and capability registry
3. LangGraph workflow adapter and checkpoints
4. Personal Assistant vertical slice
5. Research and Programming Assistant vertical slices
6. Agent dashboard, run inspection, and evaluation

**Exit gate:** New agents can be added through documented extension points and
runs remain inspectable, cancellable, and recoverable.

### Milestone 6 — Automation and browser engine

**Outcome:** Policy-controlled tools and browser workflows with approvals and
audit evidence.

**Sprints:**

1. Tool contracts, risk metadata, and grants
2. Approval and audit subsystem
3. Isolated Playwright session adapter
4. Read-only research workflow
5. Side-effecting workflow with idempotency and confirmation
6. Automation dashboard and security tests

**Exit gate:** Automation cannot bypass capability policy; representative
workflows recover safely and produce complete audit records.

### Milestone 7 — Dashboard and operational workflows

**Outcome:** Professional task, project, document, memory, automation, agent,
settings, logs, analytics, and monitoring experiences.

**Sprints:** Deliver one bounded dashboard area per sprint, including its API,
accessibility, empty/error/loading states, tests, and documentation.

**Exit gate:** All required areas are usable and accessible; operational states
and destructive actions are clear.

### Milestone 8 — Streaming assistant

**Outcome:** Stream planning and content-assistance workflows built on the
stable agent, knowledge, and event platform.

**Sprints:**

1. Stream projects, plans, titles, descriptions, hashtags
2. Talking points and question-answering context
3. Moderation policy and chat adapter contracts
4. Clip and thumbnail proposal workflows
5. Analytics and content repurposing
6. OBS adapter design and guarded integration

**Exit gate:** Suggestions and external actions are clearly separated; live
workloads fit resource and latency budgets.

### Milestone 9 — Voice

**Outcome:** Optional local speech input and output without changing agent APIs.

**Sprints:** Audio contracts, Whisper adapter, Piper adapter, streaming audio
session, dashboard controls, accessibility, and hardware profiling.

**Exit gate:** Voice services start only when required, can be cancelled, and do
not destabilize concurrent core workflows.

### Milestone 10 — Plugin system and production hardening

**Outcome:** Versioned local extensions plus backup, restore, security,
performance, packaging, and operational readiness.

**Sprints:** Plugin contracts and lifecycle; compatibility and permission
validation; backup/restore; threat-model remediation; performance tuning;
release packaging; disaster recovery exercise.

**Exit gate:** Production readiness checklist passes, backup restoration is
demonstrated, and known risks are accepted or remediated.

## Step-by-step tasks

Within each sprint:

1. Write or update the feature design and acceptance criteria.
2. Define domain behavior and public contracts.
3. Add deterministic unit tests.
4. Implement infrastructure adapters and integration tests.
5. Expose transport contracts and user experience.
6. Add observability, error handling, security, and resource limits.
7. Run focused, regression, and acceptance validation.
8. Update operational and user documentation.
9. Propose an atomic commit and the next session-sized task.

## Acceptance criteria

- Every active task is completable in one coding session.
- No milestone begins without explicit approval.
- A milestone has measurable exit evidence, not only completed code.
- Tests and documentation ship with their feature.
- Resource and security impacts are reviewed at every boundary.
- Deferred work is recorded without speculative partial implementation.

## Testing strategy

Each milestone adds tests at the lowest useful layer and maintains prior
end-to-end critical paths. Milestone exit reviews include:

- automated quality and security checks;
- target-hardware resource measurements;
- migration and recovery validation where data changes;
- documentation and acceptance-criteria review;
- known-risk and technical-debt inventory.

## Future improvements

Roadmap items may be reordered based on measured user value, hardware limits, or
security dependencies. Cloud deployment, multi-user support, and third-party
plugins remain future expansions and must not weaken local-first guarantees.

## References

- [Product requirements](../product/PRODUCT_REQUIREMENTS.md)
- [System architecture](../architecture/SYSTEM_ARCHITECTURE.md)
- [Engineering standards](../standards/ENGINEERING_STANDARDS.md)
