"""Conversation CRUD and Server-Sent Event chat routes."""

from __future__ import annotations

import asyncio
import json
from collections.abc import AsyncIterator
from http import HTTPStatus
from uuid import UUID

from fastapi import APIRouter, Query, Request, Response
from fastapi.responses import StreamingResponse

from aios_ai_engine.cancellation import CancellationReason, CancellationSource
from aios_ai_engine.events import (
    GenerationCompleted,
    GenerationEvent,
    GenerationFailed,
    GenerationStarted,
    TokenDelta,
)
from aios_api.application.conversations import ConversationApplication
from aios_api.errors import ApplicationError
from aios_api.models import (
    ConversationDetailResponse,
    ConversationListResponse,
    ConversationResponse,
    CreateConversationRequest,
    MessageResponse,
    RenameConversationRequest,
    SendMessageRequest,
)
from aios_database.conversations.records import ConversationRecord, MessageRecord


def create_conversation_router(
    application: ConversationApplication | None,
) -> APIRouter:
    """Create explicitly injected conversation routes."""
    router = APIRouter(prefix="/conversations", tags=["conversations"])

    def service() -> ConversationApplication:
        if application is None:
            raise ApplicationError(
                code="service.unavailable",
                message="Conversation service is unavailable",
                status_code=HTTPStatus.SERVICE_UNAVAILABLE,
            )
        return application

    @router.post(
        "",
        response_model=ConversationResponse,
        status_code=HTTPStatus.CREATED,
        operation_id="create_conversation",
    )
    async def create(payload: CreateConversationRequest) -> ConversationResponse:
        return _conversation_response(await service().create(payload.title))

    @router.get(
        "",
        response_model=ConversationListResponse,
        operation_id="list_conversations",
    )
    async def list_conversations(
        limit: int = Query(default=50, ge=1, le=100),
        offset: int = Query(default=0, ge=0),
        q: str | None = Query(default=None, max_length=200),
    ) -> ConversationListResponse:
        records = await service().list(limit=limit, offset=offset, search=q)
        return ConversationListResponse(
            items=tuple(_conversation_response(record) for record in records)
        )

    @router.get(
        "/{conversation_id}",
        response_model=ConversationDetailResponse,
        operation_id="get_conversation",
    )
    async def get_conversation(conversation_id: UUID) -> ConversationDetailResponse:
        result = await service().get(conversation_id)
        if result is None:
            raise _not_found()
        conversation, messages = result
        return ConversationDetailResponse(
            **_conversation_response(conversation).model_dump(),
            messages=tuple(_message_response(message) for message in messages),
        )

    @router.patch(
        "/{conversation_id}",
        response_model=ConversationResponse,
        operation_id="rename_conversation",
    )
    async def rename_conversation(
        conversation_id: UUID,
        payload: RenameConversationRequest,
    ) -> ConversationResponse:
        record = await service().rename(conversation_id, payload.title)
        if record is None:
            raise _not_found()
        return _conversation_response(record)

    @router.delete(
        "/{conversation_id}",
        status_code=HTTPStatus.NO_CONTENT,
        operation_id="delete_conversation",
    )
    async def delete_conversation(conversation_id: UUID) -> Response:
        if not await service().delete(conversation_id):
            raise _not_found()
        return Response(status_code=HTTPStatus.NO_CONTENT)

    @router.post(
        "/{conversation_id}/messages",
        response_class=StreamingResponse,
        responses={
            HTTPStatus.OK: {
                "description": "Normalized generation event stream",
                "content": {"text/event-stream": {"schema": {"type": "string"}}},
            }
        },
        operation_id="stream_conversation_message",
    )
    async def stream_message(
        conversation_id: UUID,
        payload: SendMessageRequest,
        request: Request,
    ) -> StreamingResponse:
        resolved = service()
        if await resolved.get(conversation_id) is None:
            raise _not_found()

        async def events() -> AsyncIterator[str]:
            cancellation = CancellationSource()

            async def watch_disconnect() -> None:
                while True:
                    if await request.is_disconnected():
                        cancellation.cancel(CancellationReason.CLIENT_DISCONNECT)
                        return
                    await asyncio.sleep(0.05)

            watcher = asyncio.create_task(watch_disconnect())
            try:
                async for event in resolved.stream_message(
                    conversation_id,
                    payload.content,
                    cancellation.token,
                ):
                    yield _sse(event)
            finally:
                watcher.cancel()
                await asyncio.gather(watcher, return_exceptions=True)

        return StreamingResponse(
            events(),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "X-Accel-Buffering": "no",
            },
        )

    return router


def _not_found() -> ApplicationError:
    return ApplicationError(
        code="conversation.not_found",
        message="Conversation was not found",
        status_code=HTTPStatus.NOT_FOUND,
    )


def _conversation_response(record: ConversationRecord) -> ConversationResponse:
    return ConversationResponse(
        id=record.id,
        title=record.title,
        created_at=record.created_at,
        updated_at=record.updated_at,
    )


def _message_response(record: MessageRecord) -> MessageResponse:
    return MessageResponse(
        id=record.id,
        position=record.position,
        role=record.role.value,
        content=record.content,
        created_at=record.created_at,
    )


def _sse(event: GenerationEvent) -> str:
    if isinstance(event, GenerationStarted):
        name = "generation.started"
        data: dict[str, object] = {
            "request_id": str(event.request_id),
            "sequence": event.sequence,
            "profile": str(event.profile),
        }
    elif isinstance(event, TokenDelta):
        name = "token.delta"
        data = {
            "request_id": str(event.request_id),
            "sequence": event.sequence,
            "text": event.text,
        }
    elif isinstance(event, GenerationCompleted):
        name = "generation.completed"
        data = {
            "request_id": str(event.request_id),
            "sequence": event.sequence,
            "finish_reason": event.finish_reason.value,
            "usage": {
                "input_tokens": event.usage.input_tokens,
                "output_tokens": event.usage.output_tokens,
            },
        }
    else:
        assert isinstance(event, GenerationFailed)
        name = "generation.failed"
        data = {
            "request_id": str(event.request_id),
            "sequence": event.sequence,
            "error_code": event.error_code.value,
            "message": event.public_message,
            "retryable": event.retryable,
        }
    return f"event: {name}\ndata: {json.dumps(data, separators=(',', ':'))}\n\n"
