# Conversation Management and Search

## Purpose

Let a user find prior work, rename conversations, and deliberately remove
conversations from the V1 dashboard.

## Architecture

```text
Dashboard controls -> typed Next.js proxy client -> FastAPI
                                                    |
                                      ConversationApplication
                                                    |
                                  PostgreSQL title/message search
```

Search is server-side, case-insensitive, and matches conversation titles or
message content. Results remain ordered by recent activity. Rename and delete
reuse the existing versioned conversation endpoints.

## Folder Structure

```text
infrastructure/database/.../conversations/repository.py
apps/api/.../application/conversations.py
apps/api/.../routes/conversations.py
apps/dashboard/src/
├── components/chat/chat-workspace.tsx
└── lib/api/conversations.ts
```

## Dependencies

- SQLAlchemy correlated `EXISTS` query
- FastAPI bounded query validation
- React controlled search state
- Existing Next.js conversation proxy

## Implementation Plan

1. Extend recent-list persistence with an optional bounded search term.
2. Pass the search term through the application and HTTP layers.
3. Add typed rename and delete browser operations.
4. Add a search field and per-conversation management menu.
5. Require explicit deletion confirmation.
6. Cover persistence, contracts, interaction states, and the live stack.

## Step-by-Step Tasks

1. Validate and normalize search text.
2. Match titles and message content without duplicate conversation rows.
3. Debounce dashboard search requests.
4. Support inline renaming with save/cancel.
5. Support explicit delete confirmation with cancel.
6. Keep selection and empty results coherent after mutations.

## Acceptance Criteria

- Search matches title and message content case-insensitively.
- Blank search behaves like the recent-conversation list.
- Search input is bounded and debounced.
- Rename updates the visible title without reloading the page.
- Delete requires confirmation and removes the conversation and its messages.
- Deleting the selected conversation clears the chat safely.
- Failures remain visible and do not corrupt local UI state.

## Testing Strategy

Compile repository statements in socket-free tests and verify matching against
real PostgreSQL integration data. Use ASGI tests for query validation and
Testing Library for search, rename, deletion confirmation, cancellation, and
failure behavior.

## Future Improvements

- PostgreSQL full-text search and ranking
- Search-result snippets and highlighting
- Archived conversations and recovery
- Bulk management
- Pagination cursors

## References

- [Conversation persistence](../database/CONVERSATION_PERSISTENCE.md)
- [Chat dashboard](../frontend/CHAT_DASHBOARD.md)
