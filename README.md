# Local AI Assistant

A local-first personal AI assistant for Apple Silicon.

The active target is a focused **V1**: Ollama chat, streaming responses,
conversation history and search, basic settings, PDF/TXT/Markdown RAG, and
simple user-controlled memory. Multi-agent, voice, browser automation, plugins,
authentication, cloud, and advanced workflows are postponed.

## Design goals

- Local execution and data ownership by default
- Modular agents built on shared, reusable capabilities
- Clean architecture with replaceable infrastructure adapters
- PostgreSQL and pgvector as the durable system of record
- Streaming APIs and observable background workflows
- Resource-aware operation on a 16 GB M1 MacBook Air
- A migration path to remote workers and cloud services without rewriting core
  business logic

## Documentation

- [Active V1 delivery plan](docs/roadmap/V1_PLAN.md)

- [Product requirements](docs/product/PRODUCT_REQUIREMENTS.md)
- [System architecture](docs/architecture/SYSTEM_ARCHITECTURE.md)
- [Module boundaries](docs/architecture/MODULE_BOUNDARIES.md)
- [Technology decisions](docs/architecture/TECHNOLOGY_DECISIONS.md)
- [Engineering standards](docs/standards/ENGINEERING_STANDARDS.md)
- [Git workflow](docs/standards/GIT_WORKFLOW.md)
- [Configuration and secrets](docs/standards/CONFIGURATION_AND_SECRETS.md)
- [Definition of Done](docs/standards/DEFINITION_OF_DONE.md)
- [Resource budget](docs/operations/RESOURCE_BUDGET.md)
- [Threat model](docs/security/THREAT_MODEL.md)
- [Network security](docs/security/NETWORK_SECURITY.md)
- [Data lifecycle and recovery](docs/data/DATA_LIFECYCLE.md)
- [Bootstrap specification](docs/bootstrap/BOOTSTRAP_SPECIFICATION.md)
- [Local prerequisites](docs/setup/PREREQUISITES.md)
- [Python workspace](docs/setup/PYTHON_WORKSPACE.md)
- [API foundation](docs/backend/API_FOUNDATION.md)
- [Worker foundation](docs/backend/WORKER_FOUNDATION.md)
- [Dashboard workspace](docs/frontend/DASHBOARD_WORKSPACE.md)
- [Dashboard shell and health integration](docs/frontend/DASHBOARD_SHELL.md)
- [PostgreSQL and pgvector foundation](docs/database/POSTGRESQL_FOUNDATION.md)
- [Persistence and migration foundation](docs/database/PERSISTENCE_AND_MIGRATIONS.md)
- [Conversation persistence](docs/database/CONVERSATION_PERSISTENCE.md)
- [Conversation and streaming chat API](docs/backend/CONVERSATION_AND_CHAT_API.md)
- [Chat dashboard](docs/frontend/CHAT_DASHBOARD.md)
- [Conversation management and search](docs/features/CONVERSATION_MANAGEMENT_AND_SEARCH.md)
- [Structured observability foundation](docs/operations/OBSERVABILITY_FOUNDATION.md)
- [Quality commands and CI](docs/operations/QUALITY_AND_CI.md)
- [Model gateway contracts](docs/ai/MODEL_GATEWAY_CONTRACTS.md)
- [Deterministic model fake](docs/ai/DETERMINISTIC_MODEL_FAKE.md)
- [Ollama runtime](docs/ai/OLLAMA_RUNTIME.md)
- [V1 chat model selection](docs/ai/V1_MODEL_SELECTION.md)
- [V1 chat model benchmark](docs/operations/benchmarks/V1_CHAT_MODEL.md)
- [Ollama streaming adapter](docs/ai/OLLAMA_STREAMING_ADAPTER.md)
- [Architecture decisions](docs/decisions/)
- [Milestone 0 exit review](docs/roadmap/MILESTONE_0_EXIT_REVIEW.md)
- [Milestone 1 plan](docs/roadmap/MILESTONE_1_PLAN.md)
- [Milestone 1 exit review](docs/roadmap/MILESTONE_1_EXIT_REVIEW.md)
- [Milestone 2 plan](docs/roadmap/MILESTONE_2_PLAN.md)
- [Milestone 1 core idle baseline](docs/operations/benchmarks/MILESTONE_1_CORE_IDLE.md)
- [Contributing guide](CONTRIBUTING.md)
- [Paused long-term roadmap](docs/roadmap/MASTER_ROADMAP.md)
- [Current task](Task.md)

## Planned repository layout

```text
.
├── apps/
│   ├── api/                 # FastAPI composition and transport layer
│   ├── dashboard/           # Next.js application
│   └── worker/              # Background workflow process
├── packages/
│   ├── ai_engine/           # Model gateway and inference policies
│   ├── agents/              # Agent definitions and registry
│   ├── automation/          # Automation and browser capabilities
│   ├── core/                # Domain types, ports, and shared policies
│   ├── knowledge/           # Ingestion, parsing, indexing, and RAG
│   ├── memory/              # Memory lifecycle and retrieval
│   ├── plugins/             # Plugin contracts and discovery
│   ├── prompts/             # Versioned prompt assets
│   ├── streaming/           # Event and token-stream abstractions
│   ├── voice/               # Future speech adapters
│   └── workflows/           # LangGraph workflow definitions
├── infrastructure/
│   ├── database/            # SQLAlchemy adapters and migrations
│   ├── model_runtime/       # Ollama adapters
│   ├── observability/       # Logging, metrics, and tracing setup
│   └── storage/             # Local artifact storage adapters
├── tests/                   # Cross-package integration and system tests
├── deployment/              # Docker and future deployment manifests
├── scripts/                 # Repeatable developer and operations commands
├── docs/                    # Product and engineering documentation
└── config/                  # Non-secret configuration profiles
```

This layout is the target architecture. The API, worker, core package, and
dashboard workspace portions are now implemented.

## Status

See [Task.md](Task.md) for the completed task, acceptance evidence, and the next
proposed task. New milestones begin only after explicit approval.
