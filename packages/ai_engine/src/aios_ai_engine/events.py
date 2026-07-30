"""Typed generation events and provider-independent ordering validation."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum
from uuid import UUID

from aios_ai_engine.capabilities import ModelProfileId
from aios_ai_engine.errors import ModelErrorCode, ModelGatewayError


class FinishReason(StrEnum):
    """Stable reasons a generation may complete successfully."""

    STOP = "stop"
    LENGTH = "length"


@dataclass(frozen=True, slots=True)
class GenerationUsage:
    """Normalized token accounting for one completed request."""

    input_tokens: int
    output_tokens: int

    def __post_init__(self) -> None:
        if self.input_tokens < 0 or self.output_tokens < 0:
            raise ValueError("token usage cannot be negative")


@dataclass(frozen=True, slots=True)
class GenerationStarted:
    """First event in every valid generation stream."""

    request_id: UUID
    sequence: int
    profile: ModelProfileId

    def __post_init__(self) -> None:
        _validate_sequence(self.sequence)


@dataclass(frozen=True, slots=True)
class TokenDelta:
    """One non-empty text delta from a model."""

    request_id: UUID
    sequence: int
    text: str = field(repr=False)

    def __post_init__(self) -> None:
        _validate_sequence(self.sequence)
        if not self.text:
            raise ValueError("token delta text cannot be empty")


@dataclass(frozen=True, slots=True)
class GenerationCompleted:
    """Successful terminal event for a generation stream."""

    request_id: UUID
    sequence: int
    finish_reason: FinishReason
    usage: GenerationUsage

    def __post_init__(self) -> None:
        _validate_sequence(self.sequence)


@dataclass(frozen=True, slots=True)
class GenerationFailed:
    """Safe normalized terminal failure event."""

    request_id: UUID
    sequence: int
    error_code: ModelErrorCode

    def __post_init__(self) -> None:
        _validate_sequence(self.sequence)

    @property
    def public_message(self) -> str:
        """Return the fixed safe message for the normalized error code."""
        return ModelGatewayError(self.error_code).public_message

    @property
    def retryable(self) -> bool:
        """Return the normalized retry policy."""
        return ModelGatewayError(self.error_code).retryable


GenerationEvent = GenerationStarted | TokenDelta | GenerationCompleted | GenerationFailed
_TERMINAL_EVENT_TYPES = (GenerationCompleted, GenerationFailed)


def _validate_sequence(sequence: int) -> None:
    if sequence < 0:
        raise ValueError("event sequence cannot be negative")


class EventSequenceValidator:
    """Stateful validator for one contiguous generation event stream."""

    __slots__ = ("_expected_sequence", "_request_id", "_started", "_terminal")

    def __init__(self) -> None:
        self._expected_sequence = 0
        self._request_id: UUID | None = None
        self._started = False
        self._terminal = False

    @property
    def complete(self) -> bool:
        """Return whether a valid terminal event has been accepted."""
        return self._terminal

    def accept(self, event: GenerationEvent) -> None:
        """Accept one event or raise a normalized invalid-request error."""
        if self._terminal:
            raise ModelGatewayError(ModelErrorCode.INVALID_REQUEST)
        if event.sequence != self._expected_sequence:
            raise ModelGatewayError(ModelErrorCode.INVALID_REQUEST)
        if not self._started:
            if not isinstance(event, GenerationStarted):
                raise ModelGatewayError(ModelErrorCode.INVALID_REQUEST)
            self._request_id = event.request_id
            self._started = True
        elif isinstance(event, GenerationStarted) or event.request_id != self._request_id:
            raise ModelGatewayError(ModelErrorCode.INVALID_REQUEST)

        self._expected_sequence += 1
        if isinstance(event, _TERMINAL_EVENT_TYPES):
            self._terminal = True

    def require_complete(self) -> None:
        """Reject a stream that ended without a terminal event."""
        if not self._terminal:
            raise ModelGatewayError(ModelErrorCode.INVALID_REQUEST)
