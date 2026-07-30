"""Validated configuration for the local Ollama adapter."""

from __future__ import annotations

from dataclasses import dataclass
from types import MappingProxyType
from urllib.parse import urlparse

from aios_ai_engine.capabilities import ModelDescriptor, ModelProfileId


@dataclass(frozen=True, slots=True)
class OllamaProfile:
    """Infrastructure mapping for one provider-neutral model profile."""

    descriptor: ModelDescriptor
    model: str
    digest: str
    think: bool = False
    keep_alive: str = "5m"

    def __post_init__(self) -> None:
        if not self.model.strip() or any(character.isspace() for character in self.model):
            raise ValueError("Ollama model tag must be non-empty and contain no whitespace")
        if len(self.digest) != 64 or any(
            character not in "0123456789abcdef" for character in self.digest
        ):
            raise ValueError("Ollama model digest must be 64 lowercase hexadecimal characters")
        if not self.keep_alive.endswith("m") or not self.keep_alive[:-1].isdigit():
            raise ValueError("Ollama keep-alive must be a whole number of minutes")


@dataclass(frozen=True, slots=True)
class OllamaRuntimeConfig:
    """Loopback endpoint and immutable profile mapping."""

    base_url: str
    profiles: tuple[OllamaProfile, ...]

    def __post_init__(self) -> None:
        parsed = urlparse(self.base_url)
        if (
            parsed.scheme != "http"
            or parsed.hostname not in {"127.0.0.1", "localhost"}
            or parsed.port != 11434
            or parsed.path not in {"", "/"}
            or parsed.params
            or parsed.query
            or parsed.fragment
            or parsed.username
            or parsed.password
        ):
            raise ValueError("Ollama endpoint must be loopback HTTP on port 11434")
        object.__setattr__(self, "profiles", tuple(self.profiles))
        if not self.profiles:
            raise ValueError("Ollama requires at least one configured profile")
        profile_ids = [profile.descriptor.profile for profile in self.profiles]
        if len(set(profile_ids)) != len(profile_ids):
            raise ValueError("Ollama profile identifiers must be unique")

    def profile_map(self) -> MappingProxyType[ModelProfileId, OllamaProfile]:
        """Return a read-only profile lookup."""
        return MappingProxyType({profile.descriptor.profile: profile for profile in self.profiles})
