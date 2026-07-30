"""Tests for conversation orchestration and persistence boundaries."""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from datetime import UTC, datetime
from typing import Any, cast
from uuid import UUID, uuid4

import pytest

import aios_api.application.conversations as module
from aios_ai_engine.cancellation import CancellationSource, CancellationToken
from aios_ai_engine.capabilities import ModelProfileId
from aios_ai_engine.errors import ModelErrorCode, ModelGatewayError
from aios_ai_engine.events import (
    FinishReason,
    GenerationCompleted,
    GenerationEvent,
    GenerationFailed,
    GenerationStarted,
    GenerationUsage,
    TokenDelta,
)
from aios_ai_engine.requests import GenerationRequest
from aios_database.conversations.records import (
    ConversationRecord,
    MessageRecord,
    MessageRole,
)

NOW = datetime(2026, 7, 30, tzinfo=UTC)
CONVERSATION_ID = UUID("00000000-0000-4000-8000-000000000001")


class FakeRepository:
    """In-memory repository fake shared across transaction scopes."""

    def __init__(self) -> None:
        self.conversation: ConversationRecord | None = ConversationRecord(
            CONVERSATION_ID, "Chat", NOW, NOW
        )
        self.messages: list[MessageRecord] = []
        self.fail_assistant_save = False

    async def create(self, title: str) -> ConversationRecord:
        return ConversationRecord(CONVERSATION_ID, title, NOW, NOW)

    async def get(self, conversation_id: UUID) -> ConversationRecord | None:
        return self.conversation if conversation_id == CONVERSATION_ID else None

    async def list(
        self, *, limit: int, offset: int, search: str | None = None
    ) -> tuple[ConversationRecord, ...]:
        del search
        records = () if self.conversation is None else (self.conversation,)
        return records[offset : offset + limit]

    async def history(self, conversation_id: UUID) -> tuple[MessageRecord, ...]:
        return tuple(self.messages)

    async def rename(self, conversation_id: UUID, title: str) -> ConversationRecord | None:
        if self.conversation is None or conversation_id != CONVERSATION_ID:
            return None
        self.conversation = ConversationRecord(conversation_id, title, NOW, NOW)
        return self.conversation

    async def delete(self, conversation_id: UUID) -> bool:
        exists = self.conversation is not None and conversation_id == CONVERSATION_ID
        self.conversation = None
        return exists

    async def append_message(
        self, conversation_id: UUID, role: MessageRole, content: str
    ) -> MessageRecord | None:
        if self.conversation is None or (
            role is MessageRole.ASSISTANT and self.fail_assistant_save
        ):
            return None
        record = MessageRecord(uuid4(), conversation_id, len(self.messages), role, content, NOW)
        self.messages.append(record)
        return record


class FakeProvider:
    def __init__(
        self,
        mode: str = "success",
    ) -> None:
        self.mode = mode
        self.requests: list[GenerationRequest] = []

    async def describe(self, profile: ModelProfileId) -> Any:
        raise NotImplementedError

    def generate(
        self, request: GenerationRequest, cancellation: CancellationToken
    ) -> AsyncIterator[GenerationEvent]:
        self.requests.append(request)
        return self._generate(request)

    async def _generate(self, request: GenerationRequest) -> AsyncIterator[GenerationEvent]:
        if self.mode == "raise":
            raise ModelGatewayError(ModelErrorCode.PROVIDER_UNAVAILABLE)
        if self.mode == "incomplete":
            return
        yield GenerationStarted(request.request_id, 0, request.profile)
        if self.mode == "failure":
            yield GenerationFailed(request.request_id, 1, ModelErrorCode.PROVIDER_UNAVAILABLE)
            return
        if self.mode != "empty":
            yield TokenDelta(request.request_id, 1, "local answer")
        yield GenerationCompleted(
            request.request_id,
            2 if self.mode != "empty" else 1,
            FinishReason.STOP,
            GenerationUsage(2, 2),
        )


def application(
    monkeypatch: pytest.MonkeyPatch,
    repository: FakeRepository,
    provider: FakeProvider,
) -> module.ConversationApplication:
    @asynccontextmanager
    async def fake_scope(_sessions: Any) -> AsyncIterator[object]:
        yield object()

    monkeypatch.setattr(module, "session_scope", fake_scope)
    monkeypatch.setattr(module, "ConversationRepository", lambda _session: repository)
    return module.ConversationApplication(cast(Any, object()), cast(Any, provider))


@pytest.mark.anyio
async def test_crud_operations_use_transaction_scoped_repository(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    repository = FakeRepository()
    service = application(monkeypatch, repository, FakeProvider())

    assert (await service.create("New")).title == "New"
    assert await service.get(CONVERSATION_ID) == (repository.conversation, ())
    assert await service.list(limit=10, offset=0, search="Chat") == (repository.conversation,)
    assert (await service.rename(CONVERSATION_ID, "Renamed")).title == "Renamed"  # type: ignore[union-attr]
    assert await service.delete(CONVERSATION_ID)
    assert await service.get(CONVERSATION_ID) is None
    assert not await service.delete(CONVERSATION_ID)


@pytest.mark.anyio
async def test_successful_generation_persists_both_messages(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    repository = FakeRepository()
    provider = FakeProvider()
    service = application(monkeypatch, repository, provider)

    events = [
        event
        async for event in service.stream_message(
            CONVERSATION_ID, "hello", CancellationSource().token
        )
    ]

    assert [record.role for record in repository.messages] == [
        MessageRole.USER,
        MessageRole.ASSISTANT,
    ]
    assert repository.messages[-1].content == "local answer"
    assert [message.content for message in provider.requests[0].messages] == ["hello"]
    assert isinstance(events[-1], GenerationCompleted)


@pytest.mark.anyio
@pytest.mark.parametrize("mode", ["failure", "empty", "raise", "incomplete"])
async def test_failed_generation_never_persists_assistant(
    monkeypatch: pytest.MonkeyPatch,
    mode: str,
) -> None:
    repository = FakeRepository()
    service = application(monkeypatch, repository, FakeProvider(mode))

    events = [
        event
        async for event in service.stream_message(
            CONVERSATION_ID, "hello", CancellationSource().token
        )
    ]

    assert [record.role for record in repository.messages] == [MessageRole.USER]
    assert isinstance(events[-1], GenerationFailed)


@pytest.mark.anyio
async def test_assistant_save_failure_becomes_terminal_failure(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    repository = FakeRepository()
    repository.fail_assistant_save = True
    service = application(monkeypatch, repository, FakeProvider())

    events = [
        event
        async for event in service.stream_message(
            CONVERSATION_ID, "hello", CancellationSource().token
        )
    ]

    assert isinstance(events[-1], GenerationFailed)
    assert len(repository.messages) == 1


@pytest.mark.anyio
async def test_missing_conversation_is_rejected_before_generation(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    repository = FakeRepository()
    repository.conversation = None
    provider = FakeProvider()
    service = application(monkeypatch, repository, provider)

    with pytest.raises(LookupError, match="conversation not found"):
        _ = [
            event
            async for event in service.stream_message(
                CONVERSATION_ID, "hello", CancellationSource().token
            )
        ]

    assert provider.requests == []
