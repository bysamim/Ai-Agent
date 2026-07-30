"""Reusable behavioral conformance suite for model-provider implementations."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, replace

from aios_ai_engine.cancellation import CancellationReason, CancellationSource
from aios_ai_engine.capabilities import (
    ModelCapability,
    ModelDescriptor,
    ModelProfileId,
)
from aios_ai_engine.errors import ModelErrorCode, ModelGatewayError
from aios_ai_engine.events import EventSequenceValidator
from aios_ai_engine.ports import ModelProvider
from aios_ai_engine.requests import GenerationRequest


@dataclass(frozen=True, slots=True)
class ProviderConformanceCase:
    """Fresh provider, request, and descriptor for one conformance scenario."""

    provider: ModelProvider
    request: GenerationRequest
    descriptor: ModelDescriptor


ProviderConformanceFactory = Callable[[], ProviderConformanceCase]


async def run_provider_conformance(factory: ProviderConformanceFactory) -> None:
    """Assert baseline behavior shared by every model-provider adapter."""
    discovery = factory()
    assert await discovery.provider.describe(discovery.request.profile) == discovery.descriptor

    unknown = factory()
    try:
        await unknown.provider.describe(ModelProfileId("missing"))
    except ModelGatewayError as unknown_error:
        assert unknown_error.code is ModelErrorCode.PROFILE_NOT_FOUND
    else:  # pragma: no cover - conformance failure path
        raise AssertionError("provider accepted an unknown profile")

    streaming = factory()
    validator = EventSequenceValidator()
    events = [
        event
        async for event in streaming.provider.generate(
            streaming.request,
            CancellationSource().token,
        )
    ]
    for event in events:
        validator.accept(event)
        assert event.request_id == streaming.request.request_id
    validator.require_complete()

    capability = factory()
    assert ModelCapability.STRUCTURED_OUTPUT not in capability.descriptor.capabilities
    unsupported_request = replace(
        capability.request,
        required_capabilities=(
            capability.request.required_capabilities
            | frozenset({ModelCapability.STRUCTURED_OUTPUT})
        ),
    )
    try:
        async for _ in capability.provider.generate(
            unsupported_request,
            CancellationSource().token,
        ):
            pass
    except ModelGatewayError as capability_error:
        assert capability_error.code is ModelErrorCode.CAPABILITY_UNAVAILABLE
    else:  # pragma: no cover - conformance failure path
        raise AssertionError("provider accepted an unsupported capability")

    cancelled = factory()
    source = CancellationSource()
    source.cancel(CancellationReason.USER_REQUEST)
    try:
        async for _ in cancelled.provider.generate(cancelled.request, source.token):
            pass
    except ModelGatewayError as cancellation_error:
        assert cancellation_error.code is ModelErrorCode.CANCELLED
    else:  # pragma: no cover - conformance failure path
        raise AssertionError("provider ignored pre-generation cancellation")
