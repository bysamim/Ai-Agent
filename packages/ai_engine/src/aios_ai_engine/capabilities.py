"""Model capability and configured-profile value objects."""

from __future__ import annotations

import re
from dataclasses import dataclass
from enum import StrEnum

_PROFILE_PATTERN = re.compile(r"^[a-z][a-z0-9]*(?:-[a-z0-9]+)*$")


class ModelCapability(StrEnum):
    """Provider-neutral capabilities that a configured profile may support."""

    CHAT = "chat"
    STREAMING = "streaming"
    CANCELLATION = "cancellation"
    DETERMINISTIC_SEED = "deterministic_seed"
    STRUCTURED_OUTPUT = "structured_output"
    EMBEDDING = "embedding"
    RERANKING = "reranking"


@dataclass(frozen=True, slots=True)
class ModelProfileId:
    """Stable configuration identifier that never exposes a provider model name."""

    value: str

    def __post_init__(self) -> None:
        if not _PROFILE_PATTERN.fullmatch(self.value):
            raise ValueError("model profile must be lowercase kebab-case and start with a letter")

    def __str__(self) -> str:
        return self.value


@dataclass(frozen=True, slots=True)
class ModelDescriptor:
    """Capabilities and token limits for one configured model profile."""

    profile: ModelProfileId
    capabilities: frozenset[ModelCapability]
    context_window_tokens: int
    max_output_tokens: int

    def __post_init__(self) -> None:
        object.__setattr__(self, "capabilities", frozenset(self.capabilities))
        if not self.capabilities:
            raise ValueError("model capabilities cannot be empty")
        if self.context_window_tokens <= 0:
            raise ValueError("context window tokens must be positive")
        if self.max_output_tokens <= 0:
            raise ValueError("maximum output tokens must be positive")
        if self.max_output_tokens > self.context_window_tokens:
            raise ValueError("maximum output tokens cannot exceed the context window")

    def supports(self, required: frozenset[ModelCapability]) -> bool:
        """Return whether all required capabilities are available."""
        return required <= self.capabilities
