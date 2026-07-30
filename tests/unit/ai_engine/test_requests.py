"""Tests for immutable generation requests."""

from dataclasses import FrozenInstanceError
from uuid import uuid4

import pytest

from aios_ai_engine.capabilities import ModelCapability, ModelProfileId
from aios_ai_engine.requests import (
    ChatMessage,
    GenerationLimits,
    GenerationRequest,
    MessageRole,
    SamplingOptions,
)


def make_limits() -> GenerationLimits:
    """Return valid bounded generation limits."""
    return GenerationLimits(
        max_input_tokens=4_096,
        max_output_tokens=1_024,
        timeout_seconds=120.0,
    )


def test_message_hides_content_and_is_immutable() -> None:
    private_content = "private user prompt"
    message = ChatMessage(MessageRole.USER, private_content)

    assert private_content not in repr(message)
    with pytest.raises(FrozenInstanceError):
        message.content = "changed"  # type: ignore[misc]


@pytest.mark.parametrize(
    "content",
    ["", " \n\t", "x" * (ChatMessage.MAX_CONTENT_CHARACTERS + 1)],
)
def test_message_rejects_empty_or_excessive_content(content: str) -> None:
    with pytest.raises(ValueError, match="content"):
        ChatMessage(MessageRole.USER, content)


@pytest.mark.parametrize(
    ("temperature", "top_p", "seed", "message"),
    [
        (-0.1, 0.9, None, "temperature"),
        (2.1, 0.9, None, "temperature"),
        (0.7, 0.0, None, "top_p"),
        (0.7, 1.1, None, "top_p"),
        (0.7, 0.9, -1, "seed"),
    ],
)
def test_sampling_rejects_values_outside_portable_bounds(
    temperature: float,
    top_p: float,
    seed: int | None,
    message: str,
) -> None:
    with pytest.raises(ValueError, match=message):
        SamplingOptions(temperature=temperature, top_p=top_p, seed=seed)


@pytest.mark.parametrize(
    ("input_tokens", "output_tokens", "timeout", "message"),
    [
        (0, 1, 1.0, "input"),
        (1, 0, 1.0, "output"),
        (1, 1, 0.0, "timeout"),
        (1, 1, 3_600.1, "timeout"),
    ],
)
def test_limits_require_positive_bounded_values(
    input_tokens: int,
    output_tokens: int,
    timeout: float,
    message: str,
) -> None:
    with pytest.raises(ValueError, match=message):
        GenerationLimits(input_tokens, output_tokens, timeout)


def test_generation_request_has_safe_defaults() -> None:
    request = GenerationRequest(
        request_id=uuid4(),
        profile=ModelProfileId("balanced"),
        messages=(ChatMessage(MessageRole.USER, "Hello"),),
        limits=make_limits(),
    )

    assert request.required_capabilities == frozenset(
        {
            ModelCapability.CHAT,
            ModelCapability.STREAMING,
            ModelCapability.CANCELLATION,
        }
    )
    assert request.sampling == SamplingOptions()


def test_generation_request_canonicalizes_mutable_collections() -> None:
    request = GenerationRequest(
        request_id=uuid4(),
        profile=ModelProfileId("balanced"),
        messages=[ChatMessage(MessageRole.USER, "Hello")],  # type: ignore[arg-type]
        limits=make_limits(),
        required_capabilities={ModelCapability.CHAT},  # type: ignore[arg-type]
    )

    assert isinstance(request.messages, tuple)
    assert request.required_capabilities == frozenset({ModelCapability.CHAT})


def test_generation_request_requires_messages_and_chat_capability() -> None:
    request_id = uuid4()
    profile = ModelProfileId("balanced")
    limits = make_limits()
    with pytest.raises(ValueError, match="at least one"):
        GenerationRequest(request_id, profile, (), limits)
    with pytest.raises(ValueError, match="cannot be empty"):
        GenerationRequest(
            request_id,
            profile,
            messages=(ChatMessage(MessageRole.USER, "Hello"),),
            limits=limits,
            required_capabilities=frozenset(),
        )
    with pytest.raises(ValueError, match="chat capability"):
        GenerationRequest(
            request_id,
            profile,
            messages=(ChatMessage(MessageRole.USER, "Hello"),),
            limits=limits,
            required_capabilities=frozenset({ModelCapability.EMBEDDING}),
        )
