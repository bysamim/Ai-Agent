"""Scripted deterministic implementation of the model-provider port."""

from __future__ import annotations

import asyncio
import math
from collections import deque
from collections.abc import AsyncIterator, Awaitable, Callable, Iterable, Mapping
from dataclasses import dataclass, field
from types import MappingProxyType

from aios_ai_engine.cancellation import CancellationToken
from aios_ai_engine.capabilities import (
    ModelCapability,
    ModelDescriptor,
    ModelProfileId,
)
from aios_ai_engine.errors import ModelErrorCode, ModelGatewayError
from aios_ai_engine.events import (
    FinishReason,
    GenerationCompleted,
    GenerationEvent,
    GenerationFailed,
    GenerationStarted,
    GenerationUsage,
    TokenDelta,
)
from aios_ai_engine.requests import GenerationRequest

Sleeper = Callable[[float], Awaitable[None]]


@dataclass(frozen=True, slots=True)
class EmitText:
    """Script step that emits one non-empty text delta."""

    text: str = field(repr=False)

    def __post_init__(self) -> None:
        if not self.text:
            raise ValueError("scripted text cannot be empty")


@dataclass(frozen=True, slots=True)
class Wait:
    """Script step that pauses through an injected cancellation-aware sleeper."""

    seconds: float

    def __post_init__(self) -> None:
        if not math.isfinite(self.seconds) or not 0.0 < self.seconds <= 3_600.0:
            raise ValueError("scripted wait must be finite, positive, and at most 3600 seconds")


@dataclass(frozen=True, slots=True)
class Complete:
    """Script step that completes generation successfully."""

    usage: GenerationUsage
    finish_reason: FinishReason = FinishReason.STOP


@dataclass(frozen=True, slots=True)
class Fail:
    """Script step that emits one normalized terminal failure."""

    error_code: ModelErrorCode

    def __post_init__(self) -> None:
        if self.error_code is ModelErrorCode.CANCELLED:
            raise ValueError("scripted cancellation must use a cancellation token")


ScriptStep = EmitText | Wait | Complete | Fail
_TERMINAL_STEPS = (Complete, Fail)


@dataclass(frozen=True, slots=True)
class GenerationScript:
    """Immutable deterministic sequence ending in exactly one terminal step."""

    steps: tuple[ScriptStep, ...]

    def __post_init__(self) -> None:
        object.__setattr__(self, "steps", tuple(self.steps))
        if not self.steps:
            raise ValueError("generation script cannot be empty")
        if not isinstance(self.steps[-1], _TERMINAL_STEPS):
            raise ValueError("generation script must end with a terminal step")
        if any(isinstance(step, _TERMINAL_STEPS) for step in self.steps[:-1]):
            raise ValueError("generation script cannot contain an early terminal step")


class ScriptedModelProvider:
    """FIFO provider fake with deterministic scripts and cooperative cancellation."""

    __slots__ = ("_descriptors", "_lock", "_requests", "_scripts", "_sleeper")

    def __init__(
        self,
        *,
        descriptors: Iterable[ModelDescriptor],
        scripts: Mapping[ModelProfileId, Iterable[GenerationScript]],
        sleeper: Sleeper = asyncio.sleep,
    ) -> None:
        descriptor_map = {descriptor.profile: descriptor for descriptor in descriptors}
        if not descriptor_map:
            raise ValueError("scripted provider requires at least one descriptor")
        unknown_profiles = set(scripts) - set(descriptor_map)
        if unknown_profiles:
            raise ValueError("scripts reference an unknown model profile")

        self._descriptors = MappingProxyType(descriptor_map)
        self._scripts = {
            profile: deque(profile_scripts) for profile, profile_scripts in scripts.items()
        }
        self._sleeper = sleeper
        self._lock = asyncio.Lock()
        self._requests: list[GenerationRequest] = []

    @property
    def requests(self) -> tuple[GenerationRequest, ...]:
        """Return accepted request history for explicit test inspection."""
        return tuple(self._requests)

    async def describe(self, profile: ModelProfileId) -> ModelDescriptor:
        """Return one configured descriptor or a safe normalized error."""
        try:
            return self._descriptors[profile]
        except KeyError as error:
            raise ModelGatewayError(ModelErrorCode.PROFILE_NOT_FOUND) from error

    def generate(
        self,
        request: GenerationRequest,
        cancellation: CancellationToken,
    ) -> AsyncIterator[GenerationEvent]:
        """Stream the next deterministic script for the request profile."""
        return self._generate(request, cancellation)

    async def _generate(
        self,
        request: GenerationRequest,
        cancellation: CancellationToken,
    ) -> AsyncIterator[GenerationEvent]:
        cancellation.raise_if_cancelled()
        descriptor = await self.describe(request.profile)
        self._validate_request(request, descriptor)
        script = await self._consume_script(request)

        sequence = 0
        yield GenerationStarted(request.request_id, sequence, request.profile)
        sequence += 1

        for step in script.steps:
            cancellation.raise_if_cancelled()
            if isinstance(step, EmitText):
                yield TokenDelta(request.request_id, sequence, step.text)
                sequence += 1
            elif isinstance(step, Wait):
                await self._wait_or_cancel(step.seconds, cancellation)
            elif isinstance(step, Complete):
                self._validate_usage(request, step.usage)
                yield GenerationCompleted(
                    request.request_id,
                    sequence,
                    step.finish_reason,
                    step.usage,
                )
                sequence += 1
            else:
                yield GenerationFailed(request.request_id, sequence, step.error_code)
                sequence += 1

    def _validate_request(
        self,
        request: GenerationRequest,
        descriptor: ModelDescriptor,
    ) -> None:
        if not descriptor.supports(request.required_capabilities):
            raise ModelGatewayError(ModelErrorCode.CAPABILITY_UNAVAILABLE)
        if request.sampling.seed is not None and not descriptor.supports(
            frozenset({ModelCapability.DETERMINISTIC_SEED})
        ):
            raise ModelGatewayError(ModelErrorCode.CAPABILITY_UNAVAILABLE)
        if (
            request.limits.max_output_tokens > descriptor.max_output_tokens
            or request.limits.max_input_tokens + request.limits.max_output_tokens
            > descriptor.context_window_tokens
        ):
            raise ModelGatewayError(ModelErrorCode.INVALID_REQUEST)

    @staticmethod
    def _validate_usage(request: GenerationRequest, usage: GenerationUsage) -> None:
        if (
            usage.input_tokens > request.limits.max_input_tokens
            or usage.output_tokens > request.limits.max_output_tokens
        ):
            raise ModelGatewayError(ModelErrorCode.PROVIDER_FAILURE)

    async def _consume_script(self, request: GenerationRequest) -> GenerationScript:
        async with self._lock:
            queue = self._scripts.get(request.profile)
            if queue is None or not queue:
                raise ModelGatewayError(ModelErrorCode.PROVIDER_FAILURE)
            script = queue.popleft()
            self._requests.append(request)
            return script

    async def _wait_or_cancel(
        self,
        seconds: float,
        cancellation: CancellationToken,
    ) -> None:
        async def wait_for_cancellation() -> None:
            await cancellation.wait()

        sleep_task: asyncio.Future[None] = asyncio.ensure_future(self._sleeper(seconds))
        cancellation_task = asyncio.create_task(wait_for_cancellation())
        try:
            done, _ = await asyncio.wait(
                {sleep_task, cancellation_task},
                return_when=asyncio.FIRST_COMPLETED,
            )
            if cancellation_task in done:
                sleep_task.cancel()
                await asyncio.gather(sleep_task, return_exceptions=True)
                cancellation.raise_if_cancelled()

            cancellation_task.cancel()
            await asyncio.gather(cancellation_task, return_exceptions=True)
            try:
                await sleep_task
            except Exception as error:
                raise ModelGatewayError(ModelErrorCode.PROVIDER_FAILURE) from error
        finally:
            for task in (sleep_task, cancellation_task):
                if not task.done():
                    task.cancel()
            await asyncio.gather(sleep_task, cancellation_task, return_exceptions=True)
