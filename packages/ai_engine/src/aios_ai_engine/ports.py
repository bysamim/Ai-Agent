"""Application and infrastructure ports for model generation."""

from __future__ import annotations

from collections.abc import AsyncIterator
from typing import Protocol

from aios_ai_engine.cancellation import CancellationToken
from aios_ai_engine.capabilities import ModelDescriptor, ModelProfileId
from aios_ai_engine.events import GenerationEvent
from aios_ai_engine.requests import GenerationRequest


class ModelGateway(Protocol):
    """Application-facing model gateway with policy and admission applied."""

    async def describe(self, profile: ModelProfileId) -> ModelDescriptor:
        """Describe one configured model profile."""
        ...

    def generate(
        self,
        request: GenerationRequest,
        cancellation: CancellationToken,
    ) -> AsyncIterator[GenerationEvent]:
        """Stream normalized events for one admitted generation."""
        ...


class ModelProvider(Protocol):
    """Infrastructure-facing provider port implemented by model adapters."""

    async def describe(self, profile: ModelProfileId) -> ModelDescriptor:
        """Describe one profile through normalized capability metadata."""
        ...

    def generate(
        self,
        request: GenerationRequest,
        cancellation: CancellationToken,
    ) -> AsyncIterator[GenerationEvent]:
        """Stream normalized provider output without leaking provider types."""
        ...
