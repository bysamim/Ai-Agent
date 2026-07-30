"""ASGI contract tests for conversation CRUD and SSE chat."""

from __future__ import annotations

import asyncio
import json
from collections.abc import AsyncIterator, Mapping
from datetime import UTC, datetime
from http import HTTPStatus
from typing import Any, cast
from uuid import UUID, uuid4

from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient, Response

from aios_ai_engine.cancellation import CancellationToken
from aios_ai_engine.capabilities import ModelProfileId
from aios_ai_engine.errors import ModelErrorCode
from aios_ai_engine.events import (
    FinishReason,
    GenerationCompleted,
    GenerationEvent,
    GenerationFailed,
    GenerationStarted,
    GenerationUsage,
    TokenDelta,
)
from aios_api.application.conversations import ConversationApplication
from aios_api.config import ApiSettings
from aios_api.main import create_app
from aios_database.conversations.records import (
    ConversationRecord,
    MessageRecord,
    MessageRole,
)

NOW = datetime(2026, 7, 30, tzinfo=UTC)
CONVERSATION_ID = uuid4()
REQUEST_ID = uuid4()


class FakeConversationApplication:
    """In-memory API application fake."""

    def __init__(self) -> None:
        self.conversation = ConversationRecord(
            CONVERSATION_ID,
            "New conversation",
            NOW,
            NOW,
        )
        self.message = MessageRecord(
            uuid4(),
            CONVERSATION_ID,
            0,
            MessageRole.USER,
            "hello",
            NOW,
        )
        self.deleted = False
        self.fail_stream = False

    async def create(self, title: str) -> ConversationRecord:
        return ConversationRecord(CONVERSATION_ID, title.strip(), NOW, NOW)

    async def get(
        self,
        conversation_id: UUID,
    ) -> tuple[ConversationRecord, tuple[MessageRecord, ...]] | None:
        if conversation_id != CONVERSATION_ID or self.deleted:
            return None
        return self.conversation, (self.message,)

    async def list(
        self,
        *,
        limit: int,
        offset: int,
        search: str | None = None,
    ) -> tuple[ConversationRecord, ...]:
        assert limit <= 100
        if search == "absent":
            return ()
        return () if offset else (self.conversation,)

    async def rename(
        self,
        conversation_id: UUID,
        title: str,
    ) -> ConversationRecord | None:
        if conversation_id != CONVERSATION_ID:
            return None
        self.conversation = ConversationRecord(
            CONVERSATION_ID,
            title.strip(),
            NOW,
            NOW,
        )
        return self.conversation

    async def delete(self, conversation_id: UUID) -> bool:
        if conversation_id != CONVERSATION_ID or self.deleted:
            return False
        self.deleted = True
        return True

    async def stream_message(
        self,
        conversation_id: UUID,
        content: str,
        cancellation: CancellationToken,
    ) -> AsyncIterator[GenerationEvent]:
        assert conversation_id == CONVERSATION_ID
        assert content == "Hello model"
        assert not cancellation.is_cancelled
        yield GenerationStarted(REQUEST_ID, 0, ModelProfileId("balanced"))
        yield TokenDelta(REQUEST_ID, 1, "Local")
        if self.fail_stream:
            yield GenerationFailed(
                REQUEST_ID,
                2,
                ModelErrorCode.PROVIDER_UNAVAILABLE,
            )
        else:
            yield GenerationCompleted(
                REQUEST_ID,
                2,
                FinishReason.STOP,
                GenerationUsage(3, 1),
            )


def request(
    application: FastAPI,
    method: str,
    path: str,
    *,
    json_body: Mapping[str, Any] | None = None,
) -> Response:
    async def send() -> Response:
        transport = ASGITransport(app=application)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            return await client.request(method, path, json=json_body)

    return asyncio.run(send())


def app_with(fake: FakeConversationApplication | None) -> FastAPI:
    return create_app(
        settings=ApiSettings(environment="test"),
        conversation_application=cast(ConversationApplication, fake),
    )


def test_conversation_crud_and_detail_contracts() -> None:
    fake = FakeConversationApplication()
    application = app_with(fake)

    created = request(
        application,
        "POST",
        "/api/v1/conversations",
        json_body={"title": "  Project  "},
    )
    listed = request(application, "GET", "/api/v1/conversations")
    searched = request(application, "GET", "/api/v1/conversations?q=absent")
    detail = request(
        application,
        "GET",
        f"/api/v1/conversations/{CONVERSATION_ID}",
    )
    renamed = request(
        application,
        "PATCH",
        f"/api/v1/conversations/{CONVERSATION_ID}",
        json_body={"title": "Renamed"},
    )
    deleted = request(
        application,
        "DELETE",
        f"/api/v1/conversations/{CONVERSATION_ID}",
    )

    assert created.status_code == HTTPStatus.CREATED
    assert created.json()["title"] == "Project"
    assert listed.json()["items"][0]["id"] == str(CONVERSATION_ID)
    assert searched.json()["items"] == []
    assert detail.json()["messages"][0]["content"] == "hello"
    assert renamed.json()["title"] == "Renamed"
    assert deleted.status_code == HTTPStatus.NO_CONTENT
    assert deleted.content == b""


def test_missing_unavailable_and_validation_errors_are_structured() -> None:
    fake = FakeConversationApplication()
    application = app_with(fake)
    missing_id = uuid4()

    for method, path, body in (
        ("GET", f"/api/v1/conversations/{missing_id}", None),
        ("PATCH", f"/api/v1/conversations/{missing_id}", {"title": "x"}),
        ("DELETE", f"/api/v1/conversations/{missing_id}", None),
        ("POST", f"/api/v1/conversations/{missing_id}/messages", {"content": "x"}),
    ):
        response = request(application, method, path, json_body=body)
        assert response.status_code == HTTPStatus.NOT_FOUND
        assert response.json()["error"]["code"] == "conversation.not_found"

    invalid = request(
        application,
        "POST",
        "/api/v1/conversations",
        json_body={"title": "", "unknown": True},
    )
    assert invalid.status_code == HTTPStatus.UNPROCESSABLE_ENTITY

    unavailable = request(app_with(None), "GET", "/api/v1/conversations")
    assert unavailable.status_code == HTTPStatus.SERVICE_UNAVAILABLE
    assert unavailable.json()["error"]["code"] == "service.unavailable"


def parse_sse(response: Response) -> list[tuple[str, dict[str, object]]]:
    blocks = response.text.strip().split("\n\n")
    parsed: list[tuple[str, dict[str, object]]] = []
    for block in blocks:
        event_line, data_line = block.splitlines()
        parsed.append(
            (
                event_line.removeprefix("event: "),
                json.loads(data_line.removeprefix("data: ")),
            )
        )
    return parsed


def test_streaming_success_and_failure_are_normalized_sse() -> None:
    fake = FakeConversationApplication()
    application = app_with(fake)
    path = f"/api/v1/conversations/{CONVERSATION_ID}/messages"

    success = request(
        application,
        "POST",
        path,
        json_body={"content": "Hello model"},
    )
    success_events = parse_sse(success)
    assert success.status_code == HTTPStatus.OK
    assert success.headers["content-type"].startswith("text/event-stream")
    assert success.headers["cache-control"] == "no-cache"
    assert success.headers["x-accel-buffering"] == "no"
    assert [name for name, _ in success_events] == [
        "generation.started",
        "token.delta",
        "generation.completed",
    ]
    assert success_events[1][1]["text"] == "Local"
    assert success_events[2][1]["usage"] == {
        "input_tokens": 3,
        "output_tokens": 1,
    }

    fake.fail_stream = True
    failure = request(
        application,
        "POST",
        path,
        json_body={"content": "Hello model"},
    )
    failure_events = parse_sse(failure)
    assert failure_events[-1][0] == "generation.failed"
    assert failure_events[-1][1]["error_code"] == "provider_unavailable"
    assert failure_events[-1][1]["retryable"] is True
