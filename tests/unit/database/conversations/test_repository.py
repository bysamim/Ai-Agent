"""Socket-free tests for the conversation repository."""

from __future__ import annotations

import asyncio
from collections import deque
from datetime import UTC, datetime
from typing import Any, cast
from uuid import UUID, uuid4

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from aios_database.conversations.records import MessageRole
from aios_database.conversations.repository import ConversationRepository

NOW = datetime(2026, 7, 30, tzinfo=UTC)


class FakeResult:
    """Small SQLAlchemy result fake for mapping-returning statements."""

    def __init__(self, rows: list[dict[str, object]]) -> None:
        self.rows = rows

    def mappings(self) -> FakeResult:
        return self

    def one(self) -> dict[str, object]:
        assert len(self.rows) == 1
        return self.rows[0]

    def one_or_none(self) -> dict[str, object] | None:
        assert len(self.rows) <= 1
        return None if not self.rows else self.rows[0]

    def all(self) -> list[dict[str, object]]:
        return self.rows


class FakeSession:
    """Queue deterministic execute and scalar results."""

    def __init__(
        self,
        *,
        execute_results: list[FakeResult] | None = None,
        scalar_results: list[object] | None = None,
    ) -> None:
        self.execute_results = deque(execute_results or [])
        self.scalar_results = deque(scalar_results or [])
        self.statements: list[object] = []

    async def execute(self, statement: object) -> FakeResult:
        self.statements.append(statement)
        return self.execute_results.popleft()

    async def scalar(self, statement: object) -> object:
        self.statements.append(statement)
        return self.scalar_results.popleft()


def repository(fake: FakeSession) -> ConversationRepository:
    return ConversationRepository(cast(AsyncSession, cast(Any, fake)))


def conversation_row(identifier: UUID | None = None) -> dict[str, object]:
    return {
        "id": identifier or uuid4(),
        "title": "Conversation",
        "created_at": NOW,
        "updated_at": NOW,
    }


def message_row(
    conversation_id: UUID,
    *,
    position: int = 0,
    role: str = "user",
) -> dict[str, object]:
    return {
        "id": uuid4(),
        "conversation_id": conversation_id,
        "position": position,
        "role": role,
        "content": "private message",
        "created_at": NOW,
    }


def test_create_get_list_rename_and_history() -> None:
    async def exercise() -> None:
        identifier = uuid4()
        conversation = conversation_row(identifier)
        message = message_row(identifier)
        fake = FakeSession(
            execute_results=[
                FakeResult([conversation]),
                FakeResult([conversation]),
                FakeResult([]),
                FakeResult([conversation]),
                FakeResult([conversation]),
                FakeResult([conversation]),
                FakeResult([]),
                FakeResult([message]),
            ]
        )
        repo = repository(fake)

        created = await repo.create("  Conversation  ")
        found = await repo.get(identifier)
        missing = await repo.get(uuid4())
        listed = await repo.list(limit=10, offset=2)
        searched = await repo.list(search=r"100%_local\\")
        renamed = await repo.rename(identifier, "Renamed")
        missing_rename = await repo.rename(uuid4(), "Missing")
        history = await repo.history(identifier)

        assert created.id == identifier
        assert found == created
        assert missing is None
        assert listed == (created,)
        assert searched == (created,)
        assert renamed == created
        assert missing_rename is None
        assert history[0].content == "private message"
        assert len(fake.statements) == 8
        compiled = str(
            cast(Any, fake.statements[4]).compile(compile_kwargs={"literal_binds": True})
        )
        assert "EXISTS" in compiled
        assert "ESCAPE" in compiled

    asyncio.run(exercise())


@pytest.mark.parametrize(
    ("limit", "offset", "search"),
    [(0, 0, None), (101, 0, None), (10, -1, None), (10, 0, "x" * 201)],
)
def test_list_rejects_invalid_pagination(limit: int, offset: int, search: str | None) -> None:
    async def exercise() -> None:
        with pytest.raises(ValueError):
            await repository(FakeSession()).list(limit=limit, offset=offset, search=search)

    asyncio.run(exercise())


def test_delete_reports_presence() -> None:
    async def exercise() -> None:
        repo = repository(FakeSession(scalar_results=[uuid4(), None]))
        assert await repo.delete(uuid4()) is True
        assert await repo.delete(uuid4()) is False

    asyncio.run(exercise())


def test_append_message_handles_missing_valid_and_invalid_positions() -> None:
    async def exercise() -> None:
        conversation_id = uuid4()
        missing_repo = repository(FakeSession(scalar_results=[None]))
        assert (
            await missing_repo.append_message(
                conversation_id,
                MessageRole.USER,
                "message",
            )
            is None
        )

        valid_repo = repository(
            FakeSession(
                execute_results=[
                    FakeResult(
                        [
                            message_row(
                                conversation_id,
                                position=1,
                                role="assistant",
                            )
                        ]
                    )
                ],
                scalar_results=[conversation_id, 1],
            )
        )
        appended = await valid_repo.append_message(
            conversation_id,
            MessageRole.ASSISTANT,
            "private message",
        )
        assert appended is not None
        assert appended.position == 1
        assert appended.role is MessageRole.ASSISTANT

        invalid_repo = repository(FakeSession(scalar_results=[conversation_id, "invalid"]))
        with pytest.raises(RuntimeError, match="invalid message position"):
            await invalid_repo.append_message(
                conversation_id,
                MessageRole.USER,
                "message",
            )

        with pytest.raises(ValueError, match="content"):
            await repository(FakeSession()).append_message(
                conversation_id,
                MessageRole.USER,
                " ",
            )

    asyncio.run(exercise())
