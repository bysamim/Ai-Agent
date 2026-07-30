"""Tests for Ollama runtime configuration."""

from __future__ import annotations

import pytest

from aios_ai_engine.capabilities import ModelCapability, ModelDescriptor, ModelProfileId
from aios_model_runtime import OllamaProfile, OllamaRuntimeConfig

PROFILE = ModelProfileId("balanced")
DESCRIPTOR = ModelDescriptor(
    PROFILE,
    frozenset({ModelCapability.CHAT}),
    8_192,
    2_048,
)
DIGEST = "a" * 64


def profile(**overrides: object) -> OllamaProfile:
    values: dict[str, object] = {
        "descriptor": DESCRIPTOR,
        "model": "qwen3.5:4b",
        "digest": DIGEST,
    }
    values.update(overrides)
    return OllamaProfile(**values)  # type: ignore[arg-type]


@pytest.mark.parametrize("model", ["", " ", "bad model"])
def test_profile_rejects_invalid_model_tags(model: str) -> None:
    with pytest.raises(ValueError, match="model tag"):
        profile(model=model)


@pytest.mark.parametrize("digest", ["", "A" * 64, "g" * 64, "a" * 63])
def test_profile_rejects_invalid_digests(digest: str) -> None:
    with pytest.raises(ValueError, match="digest"):
        profile(digest=digest)


@pytest.mark.parametrize("keep_alive", ["", "5", "m", "-1m", "1h"])
def test_profile_rejects_invalid_keep_alive(keep_alive: str) -> None:
    with pytest.raises(ValueError, match="keep-alive"):
        profile(keep_alive=keep_alive)


@pytest.mark.parametrize(
    "url",
    [
        "https://127.0.0.1:11434",
        "http://0.0.0.0:11434",
        "http://example.com:11434",
        "http://127.0.0.1:1234",
        "http://user:pass@127.0.0.1:11434",
        "http://127.0.0.1:11434/path",
        "http://127.0.0.1:11434?query=yes",
        "http://127.0.0.1:11434#fragment",
    ],
)
def test_runtime_rejects_noncanonical_or_nonlocal_endpoints(url: str) -> None:
    with pytest.raises(ValueError, match="loopback"):
        OllamaRuntimeConfig(url, (profile(),))


def test_runtime_requires_unique_profiles_and_copies_input() -> None:
    configured_profile = profile()
    mutable_profiles = [configured_profile]
    config = OllamaRuntimeConfig("http://localhost:11434", mutable_profiles)  # type: ignore[arg-type]
    mutable_profiles.clear()

    assert config.profiles == (configured_profile,)
    assert config.profile_map()[PROFILE] == configured_profile
    with pytest.raises(TypeError):
        config.profile_map()[PROFILE] = configured_profile  # type: ignore[index]

    with pytest.raises(ValueError, match="at least one"):
        OllamaRuntimeConfig("http://127.0.0.1:11434", ())
    with pytest.raises(ValueError, match="unique"):
        OllamaRuntimeConfig(
            "http://127.0.0.1:11434",
            (configured_profile, configured_profile),
        )
