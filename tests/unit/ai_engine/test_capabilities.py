"""Tests for provider-neutral model capabilities."""

import pytest

from aios_ai_engine.capabilities import (
    ModelCapability,
    ModelDescriptor,
    ModelProfileId,
)


@pytest.mark.parametrize(
    "value",
    ["balanced", "qwen-compact", "chat-7b-q4"],
)
def test_profile_identifier_accepts_stable_configuration_names(value: str) -> None:
    profile = ModelProfileId(value)

    assert str(profile) == value


@pytest.mark.parametrize(
    "value",
    ["", "Balanced", "qwen_compact", "-compact", "compact-", "7b-chat"],
)
def test_profile_identifier_rejects_unsafe_or_provider_like_syntax(value: str) -> None:
    with pytest.raises(ValueError, match="lowercase kebab-case"):
        ModelProfileId(value)


def test_descriptor_validates_limits_and_capability_queries() -> None:
    descriptor = ModelDescriptor(
        profile=ModelProfileId("balanced"),
        capabilities=frozenset(
            {
                ModelCapability.CHAT,
                ModelCapability.STREAMING,
            }
        ),
        context_window_tokens=8_192,
        max_output_tokens=2_048,
    )

    assert descriptor.supports(frozenset({ModelCapability.CHAT}))
    assert not descriptor.supports(frozenset({ModelCapability.EMBEDDING}))


def test_descriptor_canonicalizes_capabilities_to_an_immutable_set() -> None:
    descriptor = ModelDescriptor(
        ModelProfileId("balanced"),
        {ModelCapability.CHAT},  # type: ignore[arg-type]
        4_096,
        1_024,
    )

    assert descriptor.capabilities == frozenset({ModelCapability.CHAT})


@pytest.mark.parametrize(
    ("capabilities", "context", "output", "message"),
    [
        (frozenset(), 8_192, 1_024, "capabilities"),
        (frozenset({ModelCapability.CHAT}), 0, 1_024, "context"),
        (frozenset({ModelCapability.CHAT}), 8_192, 0, "output"),
        (frozenset({ModelCapability.CHAT}), 1_024, 2_048, "cannot exceed"),
    ],
)
def test_descriptor_rejects_invalid_capabilities_and_limits(
    capabilities: frozenset[ModelCapability],
    context: int,
    output: int,
    message: str,
) -> None:
    with pytest.raises(ValueError, match=message):
        ModelDescriptor(
            ModelProfileId("balanced"),
            capabilities,
            context,
            output,
        )
