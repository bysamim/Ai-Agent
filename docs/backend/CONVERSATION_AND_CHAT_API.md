# Conversation and Streaming Chat API

## Purpose

Expose V1 conversation management and local model chat through a versioned
FastAPI contract with durable history and Server-Sent Events (SSE).

## Architecture

```text
HTTP routes -> ConversationApplication
                   |              |
            session factory   ModelProvider
                   |              |
             PostgreSQL         Ollama
```

The normal `create_app` remains side-effect free and accepts an injected
application service. The production factory lazily creates the database engine,
session factory, and Ollama HTTP client and closes owned resources at shutdown.
The provider's bounded generation timeout is authoritative; the HTTP client's
short default timeout is disabled so a cold model can load on Apple Silicon.

For chat, the user message commits before model generation. Text deltas remain
in memory during streaming. The assistant message commits only after a
successful terminal model event; failures and cancellation do not persist
partial assistant text.

## Folder structure

```text
apps/api/src/aios_api/
├── application/conversations.py
├── routes/conversations.py
├── runtime.py
└── models.py
tests/
├── unit/api/test_conversation_application.py
└── integration/api/test_conversations.py
```

## Dependencies

- FastAPI and Starlette streaming responses
- `aios-ai-engine` provider-neutral events
- `aios-model-runtime` Ollama adapter
- `aios-database` conversation repository and transaction scope

## Implementation plan

1. Define frozen request/response and SSE event schemas.
2. Implement transaction-scoped conversation CRUD application methods.
3. Compose stored history into a bounded generation request.
4. Stream typed normalized events as SSE.
5. Persist completed assistant output.
6. Cancel generation when the client disconnects.
7. Add dependency-injected API tests, service tests, OpenAPI snapshot, and an
   opt-in real database/model smoke path.

## Step-by-step tasks

1. Create, list, search, retrieve, rename, and delete conversations.
2. Return 404 for missing conversation IDs.
3. Accept one bounded user message.
4. Emit `generation.started`, `token.delta`, `generation.completed`, or
   `generation.failed` SSE events with contiguous sequence numbers.
5. Disable proxy buffering and response caching.
6. Convert disconnects into cooperative cancellation.
7. Verify failed generations retain the user message but no partial assistant.

## Acceptance criteria

- CRUD endpoints use stable `/api/v1/conversations` paths.
- Public models reject unknown fields and bound text/pagination.
- SSE data is valid JSON and contains no provider-specific fields.
- User messages commit before generation begins.
- Only successful complete assistant output is persisted.
- Disconnect watcher tasks are always cancelled and drained.
- Production resources close on application shutdown.
- OpenAPI and deterministic tests remain current.

## Testing strategy

Application tests use fake transaction/session and scripted model providers.
Route tests use ASGI transport and injected services; normal tests never open
database or Ollama sockets. Existing opt-in database and model tests continue
covering their adapters independently.

## Future improvements

- Resume/replay event IDs
- Regeneration and message branches
- Token estimation before admission
- Conversation search and pagination cursors
- Rich generation settings
- Persisted generation failure metadata

## References

- [FastAPI streaming responses](https://fastapi.tiangolo.com/advanced/custom-response/#streamingresponse)
- [HTML Server-Sent Events](https://html.spec.whatwg.org/multipage/server-sent-events.html)
- [Conversation persistence](../database/CONVERSATION_PERSISTENCE.md)
- [Ollama streaming adapter](../ai/OLLAMA_STREAMING_ADAPTER.md)
