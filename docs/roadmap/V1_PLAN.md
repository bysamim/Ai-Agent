# V1 Delivery Plan

## Purpose

Deliver a useful, single-user local AI assistant quickly. V1 is limited to
local chat, persistence, settings, document RAG, simple memory, conversation
search, Docker support, and setup documentation.

## Architecture

```text
Next.js dashboard -> FastAPI -> application services -> Ollama
                         |              |
                         +---------- PostgreSQL/pgvector
                                        |
                                 local uploaded files
```

Provider-neutral model contracts remain in `packages/ai_engine`; Ollama details
stay in its infrastructure adapter. V1 has one assistant and no tool execution.

## Folder structure

- `apps/dashboard`: chat, history, search, documents, memory, and settings UI
- `apps/api`: HTTP and streaming composition
- `packages/ai_engine`: local model gateway
- `packages/knowledge`: parsing, chunking, retrieval, and citations
- `packages/memory`: explicit long-term memories
- `infrastructure`: Ollama, PostgreSQL/pgvector, and local file adapters
- `scripts`: repeatable local operations
- `tests`: contract, integration, and user-flow tests

Folders for agents, automation, plugins, voice, and complex workflows are not
V1 work even if earlier architecture documents mention them.

## Dependencies

- Ollama and one benchmarked Qwen model
- FastAPI, Pydantic, SQLAlchemy, and PostgreSQL with pgvector
- Next.js, React, TypeScript, Tailwind CSS, and shadcn/ui
- PDF, plain-text, and Markdown parsers
- Docker/Colima for PostgreSQL

## Implementation plan

### Milestone V1.1 — Working local chat

Install Ollama; select one model; implement its adapter; persist conversations
and messages; stream responses through FastAPI; deliver a responsive chat UI.

### Milestone V1.2 — History and settings

List, rename, delete, reopen, and search conversations. Add basic model and
generation settings with safe defaults.

### Milestone V1.3 — File upload and basic RAG

Upload PDF, TXT, and Markdown; extract and chunk text; embed into pgvector;
retrieve relevant chunks; show source citations in answers.

### Milestone V1.4 — Simple memory

Let the user create, inspect, edit, delete, and retrieve durable preference and
project memories. Do not add autonomous memory mutation.

### Milestone V1.5 — Packaging and acceptance

Complete Docker support, setup/backup documentation, end-to-end tests, resource
checks, and a clean-install acceptance run.

## Step-by-step tasks

Each task must fit one coding session and end with tests and documentation.
Only the active task is expanded in `Task.md`. The immediate sequence is:

1. Provision and verify the Ollama runtime without a model.
2. Select and benchmark one compact Qwen model.
3. Implement and conform-test the Ollama streaming adapter.
4. Build conversation storage and the streaming API.
5. Build the chat UI, then continue milestone by milestone.

## Acceptance criteria

- All V1 features work locally on the target M1 MacBook Air with 16 GB RAM.
- Data and inference remain local during normal use.
- Chat streams, persists, resumes, and reports failures clearly.
- PDF, TXT, and Markdown answers include traceable citations.
- Memory and conversation data can be viewed and deleted.
- A new checkout can be configured from the README.
- Required tests and the repository quality gate pass.

## Testing strategy

Use unit tests for domain logic, adapter contract tests, PostgreSQL integration
tests, frontend component tests, and a small end-to-end happy path. Live model
tests are opt-in because they are slower and hardware-dependent.

## Future improvements

Multi-agent orchestration, voice, browsers, automation, plugins, authentication,
cloud deployment, advanced analytics, and streaming/OBS features are postponed
until V1 is accepted.

## References

- [Ollama macOS documentation](https://docs.ollama.com/macos)
- [Ollama API documentation](https://docs.ollama.com/api/introduction)
- [PostgreSQL documentation](https://www.postgresql.org/docs/)
- [pgvector](https://github.com/pgvector/pgvector)
