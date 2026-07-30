"""Conversation repository checks against local PostgreSQL."""

from __future__ import annotations

import asyncio
import os

import pytest

from aios_database.config import DatabaseSettings
from aios_database.conversations.records import MessageRole
from aios_database.conversations.repository import ConversationRepository
from aios_database.engine import create_database_engine, create_session_factory
from aios_database.transaction import session_scope

pytestmark = [
    pytest.mark.database,
    pytest.mark.skipif(
        os.environ.get("AIOS_RUN_DATABASE_TESTS") != "1",
        reason="real database tests require explicit opt-in",
    ),
]


@pytest.mark.anyio
async def test_conversation_lifecycle_ordering_and_cascade() -> None:
    engine = create_database_engine(DatabaseSettings())
    factory = create_session_factory(engine)
    try:
        async with session_scope(factory) as session:
            repo = ConversationRepository(session)
            conversation = await repo.create()

        async def append(index: int) -> None:
            async with session_scope(factory) as session:
                appended = await ConversationRepository(session).append_message(
                    conversation.id,
                    MessageRole.USER if index % 2 == 0 else MessageRole.ASSISTANT,
                    f"message {index}",
                )
                assert appended is not None

        await asyncio.gather(*(append(index) for index in range(6)))

        async with session_scope(factory) as session:
            repo = ConversationRepository(session)
            found = await repo.get(conversation.id)
            listed = await repo.list()
            title_matches = await repo.list(search="new CONVERSATION")
            message_matches = await repo.list(search="MESSAGE 3")
            literal_wildcard_matches = await repo.list(search="%_")
            missing_matches = await repo.list(search="not present")
            history = await repo.history(conversation.id)
            renamed = await repo.rename(conversation.id, "  Renamed conversation  ")

        assert found is not None
        assert any(item.id == conversation.id for item in listed)
        assert [item.id for item in title_matches] == [conversation.id]
        assert [item.id for item in message_matches] == [conversation.id]
        assert literal_wildcard_matches == ()
        assert missing_matches == ()
        assert [message.position for message in history] == list(range(6))
        assert {message.content for message in history} == {
            f"message {index}" for index in range(6)
        }
        assert renamed is not None
        assert renamed.title == "Renamed conversation"
        assert renamed.updated_at >= conversation.updated_at

        async with session_scope(factory) as session:
            repo = ConversationRepository(session)
            assert await repo.delete(conversation.id) is True
            assert await repo.delete(conversation.id) is False

        async with session_scope(factory) as session:
            repo = ConversationRepository(session)
            assert await repo.get(conversation.id) is None
            assert await repo.history(conversation.id) == ()
            assert (
                await repo.append_message(
                    conversation.id,
                    MessageRole.USER,
                    "missing",
                )
                is None
            )
    finally:
        await engine.dispose()
