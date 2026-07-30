"""Immutable model generation request contracts."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum
from typing import ClassVar
from uuid import UUID

from aios_ai_engine.capabilities import ModelCapability, ModelProfileId


class MessageRole(StrEnum):
    """Provider-neutral conversational message roles."""

    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"


@dataclass(frozen=True, slots=True)
class ChatMessage:
    """One immutable chat message with content hidden from representations."""

    MAX_CONTENT_CHARACTERS: ClassVar[int] = 1_000_000

    role: MessageRole
    content: str = field(repr=False)

    def __post_init__(self) -> None:
        if not self.content.strip():
            raise ValueError("message content cannot be empty")
        if len(self.content) > self.MAX_CONTENT_CHARACTERS:
            raise ValueError("message content exceeds the supported character limit")


@dataclass(frozen=True, slots=True)
class SamplingOptions:
    """Portable sampling controls supported by the initial chat contract."""

    temperature: float = 0.7
    top_p: float = 0.9
    seed: int | None = None

    def __post_init__(self) -> None:
        if not 0.0 <= self.temperature <= 2.0:
            raise ValueError("temperature must be between 0.0 and 2.0")
        if not 0.0 < self.top_p <= 1.0:
            raise ValueError("top_p must be greater than 0.0 and at most 1.0")
        if self.seed is not None and self.seed < 0:
            raise ValueError("seed cannot be negative")


@dataclass(frozen=True, slots=True)
class GenerationLimits:
    """Caller-visible token and duration bounds for one generation."""

    max_input_tokens: int
    max_output_tokens: int
    timeout_seconds: float

    def __post_init__(self) -> None:
        if self.max_input_tokens <= 0:
            raise ValueError("maximum input tokens must be positive")
        if self.max_output_tokens <= 0:
            raise ValueError("maximum output tokens must be positive")
        if not 0.0 < self.timeout_seconds <= 3_600.0:
            raise ValueError("timeout must be greater than 0 and at most 3600 seconds")


_DEFAULT_CAPABILITIES = frozenset(
    {
        ModelCapability.CHAT,
        ModelCapability.STREAMING,
        ModelCapability.CANCELLATION,
    }
)


@dataclass(frozen=True, slots=True)
class GenerationRequest:
    """Complete provider-neutral request for streamed chat generation."""

    request_id: UUID
    profile: ModelProfileId
    messages: tuple[ChatMessage, ...]
    limits: GenerationLimits
    sampling: SamplingOptions = SamplingOptions()
    required_capabilities: frozenset[ModelCapability] = _DEFAULT_CAPABILITIES

    def __post_init__(self) -> None:
        object.__setattr__(self, "messages", tuple(self.messages))
        object.__setattr__(
            self,
            "required_capabilities",
            frozenset(self.required_capabilities),
        )
        if not self.messages:
            raise ValueError("generation requires at least one message")
        if not self.required_capabilities:
            raise ValueError("required capabilities cannot be empty")
        if ModelCapability.CHAT not in self.required_capabilities:
            raise ValueError("chat generation must require the chat capability")
