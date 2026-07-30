"""Tests for typed generation events and stream ordering."""

from uuid import UUID, uuid4

import pytest

from aios_ai_engine.capabilities import ModelProfileId
from aios_ai_engine.errors import ModelErrorCode, ModelGatewayError
from aios_ai_engine.events import (
    EventSequenceValidator,
    FinishReason,
    GenerationCompleted,
    GenerationFailed,
    GenerationStarted,
    GenerationUsage,
    TokenDelta,
)


def started(request_id: UUID, sequence: int = 0) -> GenerationStarted:
    """Create a start event fixture."""
    return GenerationStarted(request_id, sequence, ModelProfileId("balanced"))


def test_complete_token_stream_is_accepted() -> None:
    request_id = uuid4()
    validator = EventSequenceValidator()
    events = (
        started(request_id),
        TokenDelta(request_id, 1, "Hello"),
        TokenDelta(request_id, 2, " world"),
        GenerationCompleted(
            request_id,
            3,
            FinishReason.STOP,
            GenerationUsage(input_tokens=4, output_tokens=2),
        ),
    )

    for event in events:
        validator.accept(event)
    validator.require_complete()

    assert validator.complete
    assert "Hello" not in repr(events[1])


def test_failed_stream_exposes_only_normalized_error() -> None:
    request_id = uuid4()
    failure = GenerationFailed(request_id, 1, ModelErrorCode.PROVIDER_UNAVAILABLE)
    validator = EventSequenceValidator()

    validator.accept(started(request_id))
    validator.accept(failure)

    assert validator.complete
    assert failure.retryable
    assert failure.public_message == "The local model service is unavailable."


def test_events_reject_negative_sequences() -> None:
    request_id = uuid4()
    profile = ModelProfileId("balanced")
    usage = GenerationUsage(0, 0)

    with pytest.raises(ValueError, match="sequence"):
        GenerationStarted(request_id, -1, profile)
    with pytest.raises(ValueError, match="sequence"):
        TokenDelta(request_id, -1, "x")
    with pytest.raises(ValueError, match="sequence"):
        GenerationCompleted(request_id, -1, FinishReason.STOP, usage)
    with pytest.raises(ValueError, match="sequence"):
        GenerationFailed(request_id, -1, ModelErrorCode.PROVIDER_FAILURE)


def test_delta_rejects_empty_text_and_usage_rejects_negative_counts() -> None:
    with pytest.raises(ValueError, match="cannot be empty"):
        TokenDelta(uuid4(), 0, "")
    with pytest.raises(ValueError, match="cannot be negative"):
        GenerationUsage(-1, 0)
    with pytest.raises(ValueError, match="cannot be negative"):
        GenerationUsage(0, -1)


def test_sequence_validator_rejects_invalid_transitions() -> None:
    request_id = uuid4()

    validator = EventSequenceValidator()
    with pytest.raises(ModelGatewayError) as before_start:
        validator.accept(TokenDelta(request_id, 0, "x"))
    assert before_start.value.code is ModelErrorCode.INVALID_REQUEST

    validator = EventSequenceValidator()
    with pytest.raises(ModelGatewayError):
        validator.accept(started(request_id, sequence=1))

    validator = EventSequenceValidator()
    validator.accept(started(request_id))
    with pytest.raises(ModelGatewayError):
        validator.accept(started(request_id, sequence=1))

    validator = EventSequenceValidator()
    validator.accept(started(request_id))
    with pytest.raises(ModelGatewayError):
        validator.accept(TokenDelta(uuid4(), 1, "x"))

    validator = EventSequenceValidator()
    validator.accept(started(request_id))
    validator.accept(GenerationFailed(request_id, 1, ModelErrorCode.CANCELLED))
    with pytest.raises(ModelGatewayError):
        validator.accept(TokenDelta(request_id, 2, "late"))


def test_sequence_validator_requires_terminal_event() -> None:
    validator = EventSequenceValidator()

    with pytest.raises(ModelGatewayError):
        validator.require_complete()

    validator.accept(started(uuid4()))
    with pytest.raises(ModelGatewayError):
        validator.require_complete()
