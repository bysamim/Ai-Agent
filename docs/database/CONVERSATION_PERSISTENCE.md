# Conversation Persistence

## Purpose

Persist V1 conversations and ordered chat messages in PostgreSQL so future
streaming requests can reopen history reliably after process restarts.

## Architecture

```text
application transaction
        |
ConversationRepository
        |
SQLAlchemy AsyncSession
        |
aios_system.conversations 1 --- * aios_system.messages
```

The repository participates in the caller's transaction and never commits.
Immutable records cross the repository boundary; ORM rows remain internal.
Appending a message locks its parent conversation before assigning the next
position, preventing duplicate ordering under concurrent writes.

## Folder structure

```text
infrastructure/database/
├── migrations/versions/0002_conversations.py
└── src/aios_database/conversations/
    ├── __init__.py
    ├── models.py
    ├── records.py
    └── repository.py
tests/
├── unit/database/conversations/
└── integration/database/test_conversations.py
```

## Dependencies

- PostgreSQL 17
- SQLAlchemy 2 async ORM
- psycopg 3
- Alembic
- Python UUID and timezone-aware datetime values

No SQLite substitute is used for persistence behavior.

## Implementation plan

1. Define conversation and message tables with deterministic constraints.
2. Add a reversible Alembic migration and least-privilege grants.
3. Define immutable records and bounded title/content validation.
4. Implement create, get, list, rename, delete, append, and ordered-history
   repository operations.
5. Add socket-free unit tests for validation and statement behavior.
6. Add opt-in PostgreSQL integration tests for the complete lifecycle,
   rollback, cascading delete, and concurrent ordering.

## Step-by-step tasks

1. Create a conversation with a UUID, default title, and UTC timestamps.
2. Append user and assistant messages with zero-based positions.
3. Read messages in position order.
4. List conversations by most recently updated.
5. Rename a conversation with a bounded non-empty title.
6. Delete a conversation and verify messages cascade.
7. Return `None`/`False` for missing records without exposing SQL errors.

## Acceptance criteria

- IDs are application-generated UUIDs.
- Titles are 1–200 trimmed characters.
- Message content is 1–1,000,000 characters and never included in `repr`.
- Roles are limited to system, user, and assistant.
- `(conversation_id, position)` is unique and position is non-negative.
- Appending updates the conversation timestamp.
- History ordering is deterministic.
- Delete cascades to messages.
- Repository methods do not commit.
- Migrations upgrade and downgrade without data-destructive shortcuts.

## Testing strategy

Unit tests validate records and compile repository statements without a
network. Marked integration tests run only against the approved local
PostgreSQL service and clean up conversations they create. The database
persistence script applies migrations first and preserves the durable volume.

## Future improvements

- Full-text conversation search
- Pagination cursors
- Message generation status and retry metadata
- Branching/regeneration relationships
- Archival and retention policies
- Export/import

## References

- [Persistence foundation](PERSISTENCE_AND_MIGRATIONS.md)
- [SQLAlchemy asyncio](https://docs.sqlalchemy.org/en/20/orm/extensions.html#asyncio)
- [PostgreSQL row locking](https://www.postgresql.org/docs/current/explicit-locking.html)
