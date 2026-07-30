"""Tests for admission and model port contracts."""

import asyncio
from collections.abc import AsyncIterator
from types import TracebackType
from uuid import uuid4

import pytest

from aios_ai_engine.cancellation import CancellationSource, CancellationToken
from aios_ai_engine.capabilities import (
    ModelCapability,
    ModelDescriptor,
    ModelProfileId,
)
from aios_ai_engine.events import (
    FinishReason,
    GenerationCompleted,
    GenerationEvent,
    GenerationStarted,
    GenerationUsage,
)
from aios_ai_engine.ports import ModelGateway, ModelProvider
from aios_ai_engine.requests import (
    ChatMessage,
    GenerationLimits,
    GenerationRequest,
    MessageRole,
)
from aios_ai_engine.resources import (
    AdmissionRequest,
    ResourceAdmissionController,
    ResourceLease,
    WorkloadClass,
)


class FakeLease:
    """Minimal idempotent lease proving the async context contract."""

    def __init__(self) -> None:
        self._released = False

    @property
    def released(self) -> bool:
        return self._released

    async def release(self) -> None:
        self._released = True

    async def __aenter__(self) -> ResourceLease:
        return self

    async def __aexit__(
        self,
        exception_type: type[BaseException] | None,
        exception: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        await self.release()


class FakeAdmissionController:
    """Typed admission controller fixture."""

    def __init__(self) -> None:
        self.lease = FakeLease()

    async def acquire(self, request: AdmissionRequest) -> ResourceLease:
        assert request.heavy_slots == 1
        return self.lease


class FakeModelPort:
    """Typed model gateway/provider fixture without infrastructure."""

    async def describe(self, profile: ModelProfileId) -> ModelDescriptor:
        return ModelDescriptor(
            profile,
            frozenset(
                {
                    ModelCapability.CHAT,
                    ModelCapability.STREAMING,
                    ModelCapability.CANCELLATION,
                }
            ),
            context_window_tokens=4_096,
            max_output_tokens=1_024,
        )

    async def _events(
        self,
        request: GenerationRequest,
        cancellation: CancellationToken,
    ) -> AsyncIterator[GenerationEvent]:
        cancellation.raise_if_cancelled()
        yield GenerationStarted(request.request_id, 0, request.profile)
        yield GenerationCompleted(
            request.request_id,
            1,
            FinishReason.STOP,
            GenerationUsage(1, 0),
        )

    def generate(
        self,
        request: GenerationRequest,
        cancellation: CancellationToken,
    ) -> AsyncIterator[GenerationEvent]:
        return self._events(request, cancellation)


def test_admission_request_allows_exactly_one_heavy_slot() -> None:
    request = AdmissionRequest(uuid4(), ModelProfileId("balanced"))

    assert request.workload is WorkloadClass.INTERACTIVE_GENERATION
    assert request.heavy_slots == 1
    with pytest.raises(ValueError, match="exactly one"):
        AdmissionRequest(request.request_id, request.profile, heavy_slots=0)
    with pytest.raises(ValueError, match="exactly one"):
        AdmissionRequest(request.request_id, request.profile, heavy_slots=2)


def test_lease_releases_on_normal_and_exceptional_exit() -> None:
    async def exercise() -> None:
        controller: ResourceAdmissionController = FakeAdmissionController()
        admission = AdmissionRequest(uuid4(), ModelProfileId("balanced"))
        lease = await controller.acquire(admission)
        async with lease:
            released_inside = lease.released
            assert not released_inside
        released_after = lease.released
        assert released_after

        exceptional = FakeLease()
        with pytest.raises(RuntimeError):
            async with exceptional:
                raise RuntimeError("synthetic test failure")
        assert exceptional.released

    asyncio.run(exercise())


def test_lease_release_is_idempotent() -> None:
    async def exercise() -> None:
        lease = FakeLease()
        await lease.release()
        await lease.release()
        assert lease.released

    asyncio.run(exercise())


def test_gateway_and_provider_protocols_support_normalized_streams() -> None:
    async def exercise(port: ModelGateway) -> None:
        request = GenerationRequest(
            uuid4(),
            ModelProfileId("balanced"),
            (ChatMessage(MessageRole.USER, "Hello"),),
            GenerationLimits(1_024, 128, 30.0),
        )
        descriptor = await port.describe(request.profile)
        events = [event async for event in port.generate(request, CancellationSource().token)]

        assert descriptor.supports(request.required_capabilities)
        assert len(events) == 2

    fake = FakeModelPort()
    gateway: ModelGateway = fake
    provider: ModelProvider = fake
    asyncio.run(exercise(gateway))
    asyncio.run(exercise(provider))
