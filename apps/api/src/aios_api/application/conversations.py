"""Conversation CRUD and streaming-chat application service."""

from __future__ import annotations

from collections.abc import AsyncIterator
from uuid import UUID, uuid4

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from aios_ai_engine.cancellation import CancellationToken
from aios_ai_engine.capabilities import ModelProfileId
from aios_ai_engine.errors import ModelErrorCode, ModelGatewayError
from aios_ai_engine.events import (
    GenerationCompleted,
    GenerationEvent,
    GenerationFailed,
    GenerationStarted,
    TokenDelta,
)
from aios_ai_engine.ports import ModelProvider
from aios_ai_engine.requests import (
    ChatMessage,
    GenerationLimits,
    GenerationRequest,
    SamplingOptions,
)
from aios_ai_engine.requests import MessageRole as ModelMessageRole
from aios_database.conversations.records import (
    ConversationRecord,
    MessageRecord,
    MessageRole,
)
from aios_database.conversations.repository import ConversationRepository
from aios_database.transaction import session_scope

DEFAULT_PROFILE = ModelProfileId("balanced")


class ConversationApplication:
    """Coordinate transaction-scoped history and local model generation."""

    __slots__ = ("_profile", "_provider", "_sessions")

    def __init__(
        self,
        sessions: async_sessionmaker[AsyncSession],
        provider: ModelProvider,
        *,
        profile: ModelProfileId = DEFAULT_PROFILE,
    ) -> None:
        self._sessions = sessions
        self._provider = provider
        self._profile = profile

    async def create(self, title: str) -> ConversationRecord:
        """Create one durable conversation."""
        async with session_scope(self._sessions) as session:
            return await ConversationRepository(session).create(title)

    async def get(
        self,
        conversation_id: UUID,
    ) -> tuple[ConversationRecord, tuple[MessageRecord, ...]] | None:
        """Return one conversation and its ordered history."""
        async with session_scope(self._sessions) as session:
            repository = ConversationRepository(session)
            conversation = await repository.get(conversation_id)
            if conversation is None:
                return None
            return conversation, await repository.history(conversation_id)

    async def list(
        self,
        *,
        limit: int,
        offset: int,
        search: str | None = None,
    ) -> tuple[ConversationRecord, ...]:
        """Return recent conversation summaries."""
        async with session_scope(self._sessions) as session:
            return await ConversationRepository(session).list(
                limit=limit,
                offset=offset,
                search=search,
            )

    async def rename(
        self,
        conversation_id: UUID,
        title: str,
    ) -> ConversationRecord | None:
        """Rename one conversation."""
        async with session_scope(self._sessions) as session:
            return await ConversationRepository(session).rename(conversation_id, title)

    async def delete(self, conversation_id: UUID) -> bool:
        """Delete one conversation."""
        async with session_scope(self._sessions) as session:
            return await ConversationRepository(session).delete(conversation_id)

    def stream_message(
        self,
        conversation_id: UUID,
        content: str,
        cancellation: CancellationToken,
    ) -> AsyncIterator[GenerationEvent]:
        """Persist a user message, stream generation, then persist completion."""
        return self._stream_message(conversation_id, content, cancellation)

    async def _stream_message(
        self,
        conversation_id: UUID,
        content: str,
        cancellation: CancellationToken,
    ) -> AsyncIterator[GenerationEvent]:
        async with session_scope(self._sessions) as session:
            repository = ConversationRepository(session)
            conversation = await repository.get(conversation_id)
            if conversation is None:
                raise LookupError("conversation not found")
            history = await repository.history(conversation_id)
            user_message = await repository.append_message(
                conversation_id,
                MessageRole.USER,
                content,
            )
            if user_message is None:  # pragma: no cover - same-transaction invariant
                raise LookupError("conversation not found")

        request = GenerationRequest(
            request_id=uuid4(),
            profile=self._profile,
            messages=(
                *(
                    ChatMessage(ModelMessageRole(message.role.value), message.content)
                    for message in history
                ),
                ChatMessage(ModelMessageRole.USER, content),
            ),
            limits=GenerationLimits(
                max_input_tokens=7_168,
                max_output_tokens=1_024,
                timeout_seconds=120.0,
            ),
            sampling=SamplingOptions(),
        )

        assistant_parts: list[str] = []
        last_sequence = -1
        started = False
        terminal = False
        try:
            async for event in self._provider.generate(request, cancellation):
                last_sequence = event.sequence
                started = started or isinstance(event, GenerationStarted)
                if isinstance(event, TokenDelta):
                    assistant_parts.append(event.text)
                    yield event
                elif isinstance(event, GenerationCompleted):
                    terminal = True
                    assistant_content = "".join(assistant_parts)
                    if not assistant_content.strip():
                        yield GenerationFailed(
                            request.request_id,
                            event.sequence,
                            ModelErrorCode.PROVIDER_FAILURE,
                        )
                        return
                    async with session_scope(self._sessions) as session:
                        saved = await ConversationRepository(session).append_message(
                            conversation_id,
                            MessageRole.ASSISTANT,
                            assistant_content,
                        )
                    if saved is None:
                        yield GenerationFailed(
                            request.request_id,
                            event.sequence,
                            ModelErrorCode.PROVIDER_FAILURE,
                        )
                        return
                    yield event
                else:
                    terminal = True
                    yield event
            if not terminal:
                if not started:
                    last_sequence = 0
                    yield GenerationStarted(request.request_id, 0, request.profile)
                yield GenerationFailed(
                    request.request_id,
                    last_sequence + 1,
                    ModelErrorCode.PROVIDER_FAILURE,
                )
        except ModelGatewayError as error:
            if not started:
                last_sequence = 0
                yield GenerationStarted(request.request_id, 0, request.profile)
            yield GenerationFailed(
                request.request_id,
                last_sequence + 1,
                error.code,
            )
