"""Transaction-scoped PostgreSQL conversation repository."""

from __future__ import annotations

from uuid import UUID, uuid4

from sqlalchemy import delete, exists, func, insert, or_, select, update
from sqlalchemy.engine import RowMapping
from sqlalchemy.ext.asyncio import AsyncSession

from aios_database.conversations.models import ConversationRow, MessageRow
from aios_database.conversations.records import (
    ConversationRecord,
    MessageRecord,
    MessageRole,
    normalize_title,
    validate_content,
)

_CONVERSATION_COLUMNS = (
    ConversationRow.id,
    ConversationRow.title,
    ConversationRow.created_at,
    ConversationRow.updated_at,
)
_MESSAGE_COLUMNS = (
    MessageRow.id,
    MessageRow.conversation_id,
    MessageRow.position,
    MessageRow.role,
    MessageRow.content,
    MessageRow.created_at,
)


class ConversationRepository:
    """Persist conversations inside a caller-owned SQLAlchemy transaction."""

    __slots__ = ("_session",)

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(self, title: str = "New conversation") -> ConversationRecord:
        """Create and return one conversation."""
        conversation_id = uuid4()
        statement = (
            insert(ConversationRow)
            .values(id=conversation_id, title=normalize_title(title))
            .returning(*_CONVERSATION_COLUMNS)
        )
        row = (await self._session.execute(statement)).mappings().one()
        return _conversation(row)

    async def get(self, conversation_id: UUID) -> ConversationRecord | None:
        """Return one conversation or `None`."""
        statement = select(*_CONVERSATION_COLUMNS).where(ConversationRow.id == conversation_id)
        row = (await self._session.execute(statement)).mappings().one_or_none()
        return None if row is None else _conversation(row)

    async def list(
        self,
        *,
        limit: int = 50,
        offset: int = 0,
        search: str | None = None,
    ) -> tuple[ConversationRecord, ...]:
        """List most recently updated conversations with bounded pagination."""
        if not 1 <= limit <= 100:
            raise ValueError("conversation list limit must be between 1 and 100")
        if offset < 0:
            raise ValueError("conversation list offset cannot be negative")
        normalized_search = search.strip() if search is not None else ""
        if len(normalized_search) > 200:
            raise ValueError("conversation search exceeds 200 characters")
        statement = (
            select(*_CONVERSATION_COLUMNS)
            .order_by(ConversationRow.updated_at.desc(), ConversationRow.id.desc())
            .limit(limit)
            .offset(offset)
        )
        if normalized_search:
            pattern = f"%{_escape_like(normalized_search)}%"
            message_match = exists(
                select(MessageRow.id).where(
                    MessageRow.conversation_id == ConversationRow.id,
                    MessageRow.content.ilike(pattern, escape="\\"),
                )
            )
            statement = statement.where(
                or_(
                    ConversationRow.title.ilike(pattern, escape="\\"),
                    message_match,
                )
            )
        rows = (await self._session.execute(statement)).mappings().all()
        return tuple(_conversation(row) for row in rows)

    async def rename(
        self,
        conversation_id: UUID,
        title: str,
    ) -> ConversationRecord | None:
        """Rename one conversation and update its activity timestamp."""
        statement = (
            update(ConversationRow)
            .where(ConversationRow.id == conversation_id)
            .values(title=normalize_title(title), updated_at=func.now())
            .returning(*_CONVERSATION_COLUMNS)
        )
        row = (await self._session.execute(statement)).mappings().one_or_none()
        return None if row is None else _conversation(row)

    async def delete(self, conversation_id: UUID) -> bool:
        """Delete one conversation and its messages."""
        statement = (
            delete(ConversationRow)
            .where(ConversationRow.id == conversation_id)
            .returning(ConversationRow.id)
        )
        return (await self._session.scalar(statement)) is not None

    async def append_message(
        self,
        conversation_id: UUID,
        role: MessageRole,
        content: str,
    ) -> MessageRecord | None:
        """Append one message after serializing writers on the conversation."""
        validate_content(content)
        lock_statement = (
            update(ConversationRow)
            .where(ConversationRow.id == conversation_id)
            .values(updated_at=func.now())
            .returning(ConversationRow.id)
        )
        if (await self._session.scalar(lock_statement)) is None:
            return None

        position_statement = select(func.coalesce(func.max(MessageRow.position), -1) + 1).where(
            MessageRow.conversation_id == conversation_id
        )
        position = await self._session.scalar(position_statement)
        if not isinstance(position, int):
            raise RuntimeError("database returned an invalid message position")

        statement = (
            insert(MessageRow)
            .values(
                id=uuid4(),
                conversation_id=conversation_id,
                position=position,
                role=role.value,
                content=content,
            )
            .returning(*_MESSAGE_COLUMNS)
        )
        row = (await self._session.execute(statement)).mappings().one()
        return _message(row)

    async def history(self, conversation_id: UUID) -> tuple[MessageRecord, ...]:
        """Return complete message history in deterministic order."""
        statement = (
            select(*_MESSAGE_COLUMNS)
            .where(MessageRow.conversation_id == conversation_id)
            .order_by(MessageRow.position.asc())
        )
        rows = (await self._session.execute(statement)).mappings().all()
        return tuple(_message(row) for row in rows)


def _conversation(row: RowMapping) -> ConversationRecord:
    return ConversationRecord(
        id=row["id"],
        title=row["title"],
        created_at=row["created_at"],
        updated_at=row["updated_at"],
    )


def _escape_like(value: str) -> str:
    """Escape SQL LIKE metacharacters so search text remains literal."""
    return value.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def _message(row: RowMapping) -> MessageRecord:
    return MessageRecord(
        id=row["id"],
        conversation_id=row["conversation_id"],
        position=row["position"],
        role=MessageRole(row["role"]),
        content=row["content"],
        created_at=row["created_at"],
    )
