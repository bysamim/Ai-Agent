# Chat Dashboard

## Purpose

Provide the first usable AI-OS experience: create and select conversations,
review durable history, send a prompt, and render local model output as it
streams.

## Architecture

```text
Chat workspace -> typed browser client -> same-origin Next.js proxy
                                              |
                                      FastAPI conversation API
```

The browser never needs backend configuration or cross-origin permission. A
small Next.js route handler forwards only the conversation API paths to the
validated loopback backend URL. The browser client validates JSON responses and
provider-neutral SSE events before updating UI state.

## Folder Structure

```text
apps/dashboard/src/
├── app/api/conversations/[[...path]]/route.ts
├── components/chat/
│   └── chat-workspace.tsx
└── lib/api/
    └── conversations.ts
```

## Dependencies

- Next.js App Router and route handlers
- React client state
- Zod runtime contract validation
- Native Fetch API streaming
- Existing Tailwind CSS and shadcn-style UI primitives

## Implementation Plan

1. Add typed conversation, message, and SSE schemas.
2. Add a restricted same-origin backend proxy.
3. Load and select recent conversations.
4. Create conversations and load ordered history.
5. Optimistically render user input and stream assistant deltas.
6. Handle empty, loading, unavailable, and generation-failure states.
7. Add responsive layout and accessible controls.

## Step-by-Step Tasks

1. Implement CRUD and streaming client functions.
2. Implement a safe incremental SSE decoder.
3. Replace the overview screen with the chat workspace.
4. Add conversation navigation and prompt composer.
5. Add component and transport tests.
6. Validate against the real local API and model.

## Acceptance Criteria

- A user can create and select a conversation.
- Reloading a conversation displays its persisted ordered messages.
- User input appears immediately and assistant text grows incrementally.
- The composer is disabled while generation is active.
- Transport, contract, and generation failures are understandable and retryable.
- Empty and loading states do not shift the main layout.
- Keyboard submission works while Shift+Enter inserts a newline.
- The layout is usable on mobile and desktop.

## Testing Strategy

Use mocked fetch streams for deterministic API-client tests and Testing Library
for user-visible component behavior. The final smoke test runs the production
dashboard against real FastAPI, PostgreSQL, and Ollama services.

## Future Improvements

- Rename/delete controls
- Conversation search
- Markdown rendering and code highlighting
- Stop-generation control
- Retry/regenerate actions
- Virtualized long histories

## References

- [Conversation and streaming API](../backend/CONVERSATION_AND_CHAT_API.md)
- [Next.js route handlers](https://nextjs.org/docs/app/getting-started/route-handlers)
- [Server-Sent Events](https://html.spec.whatwg.org/multipage/server-sent-events.html)
