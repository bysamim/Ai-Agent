"""Tests for the deterministic scripted model provider."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator
from dataclasses import replace
from uuid import uuid4

import pytest

from aios_ai_engine.cancellation import CancellationReason, CancellationSource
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
    GenerationUsage,
    TokenDelta,
)
from aios_ai_engine.requests import (
    ChatMessage,
    GenerationLimits,
    GenerationRequest,
    MessageRole,
    SamplingOptions,
)
from aios_ai_engine.testing import (
    Complete,
    EmitText,
    Fail,
    GenerationScript,
    ScriptedModelProvider,
    Wait,
)

PROFILE = ModelProfileId("balanced")
CAPABILITIES = frozenset(
    {
        ModelCapability.CHAT,
        ModelCapability.STREAMING,
        ModelCapability.CANCELLATION,
    }
)


def descriptor(
    *,
    capabilities: frozenset[ModelCapability] = CAPABILITIES,
) -> ModelDescriptor:
    """Return the standard fake profile descriptor."""
    return ModelDescriptor(PROFILE, capabilities, 4_096, 1_024)


def request(
    *,
    limits: GenerationLimits | None = None,
    sampling: SamplingOptions | None = None,
) -> GenerationRequest:
    """Return a valid deterministic request."""
    return GenerationRequest(
        uuid4(),
        PROFILE,
        (ChatMessage(MessageRole.USER, "private prompt"),),
        limits or GenerationLimits(2_048, 512, 30.0),
        sampling or SamplingOptions(),
    )


def success_script(text: str = "answer") -> GenerationScript:
    """Return a short successful script."""
    return GenerationScript(
        (
            EmitText(text),
            Complete(GenerationUsage(input_tokens=2, output_tokens=1)),
        )
    )


def provider_with(
    *scripts: GenerationScript,
    model_descriptor: ModelDescriptor | None = None,
    sleeper: object | None = None,
) -> ScriptedModelProvider:
    """Build a provider with one profile and the supplied FIFO scripts."""
    arguments: dict[str, object] = {
        "descriptors": (model_descriptor or descriptor(),),
        "scripts": {PROFILE: scripts},
    }
    if sleeper is not None:
        arguments["sleeper"] = sleeper
    return ScriptedModelProvider(**arguments)  # type: ignore[arg-type]


async def collect(
    provider: ScriptedModelProvider,
    generation_request: GenerationRequest,
    source: CancellationSource | None = None,
) -> list[GenerationEvent]:
    """Collect one provider stream."""
    cancellation = source or CancellationSource()
    return [event async for event in provider.generate(generation_request, cancellation.token)]


@pytest.mark.parametrize(
    "text",
    [
        "",
    ],
)
def test_emit_text_rejects_empty_content(text: str) -> None:
    with pytest.raises(ValueError, match="cannot be empty"):
        EmitText(text)


@pytest.mark.parametrize("seconds", [0.0, -1.0, float("inf"), float("nan"), 3_600.1])
def test_wait_requires_a_positive_finite_bound(seconds: float) -> None:
    with pytest.raises(ValueError, match="scripted wait"):
        Wait(seconds)


def test_fail_requires_cancellation_to_use_the_token() -> None:
    with pytest.raises(ValueError, match="cancellation token"):
        Fail(ModelErrorCode.CANCELLED)


def test_script_requires_exactly_one_final_terminal_step() -> None:
    with pytest.raises(ValueError, match="cannot be empty"):
        GenerationScript(())
    with pytest.raises(ValueError, match="must end"):
        GenerationScript((EmitText("partial"),))
    with pytest.raises(ValueError, match="early terminal"):
        GenerationScript(
            (
                Complete(GenerationUsage(0, 0)),
                Complete(GenerationUsage(0, 0)),
            )
        )


def test_script_canonicalizes_steps_and_hides_text() -> None:
    mutable_steps = [
        EmitText("private generated text"),
        Complete(GenerationUsage(1, 1)),
    ]
    script = GenerationScript(mutable_steps)  # type: ignore[arg-type]
    mutable_steps.clear()

    assert len(script.steps) == 2
    assert "private generated text" not in repr(script)


def test_provider_requires_descriptors_and_known_script_profiles() -> None:
    with pytest.raises(ValueError, match="at least one descriptor"):
        ScriptedModelProvider(descriptors=(), scripts={})
    with pytest.raises(ValueError, match="unknown model profile"):
        ScriptedModelProvider(
            descriptors=(descriptor(),),
            scripts={ModelProfileId("other"): (success_script(),)},
        )


def test_provider_streams_fifo_scripts_and_records_accepted_requests() -> None:
    async def exercise() -> None:
        fake = provider_with(success_script("first"), success_script("second"))
        first_request = request()
        second_request = request()

        first_events = await collect(fake, first_request)
        second_events = await collect(fake, second_request)

        assert [event.text for event in first_events if isinstance(event, TokenDelta)] == ["first"]
        assert [event.text for event in second_events if isinstance(event, TokenDelta)] == [
            "second"
        ]
        assert fake.requests == (first_request, second_request)

    asyncio.run(exercise())


def test_provider_emits_normalized_failure_and_length_completion() -> None:
    async def exercise() -> None:
        fake = provider_with(
            GenerationScript((Fail(ModelErrorCode.PROVIDER_UNAVAILABLE),)),
            GenerationScript(
                (
                    Complete(
                        GenerationUsage(3, 4),
                        finish_reason=FinishReason.LENGTH,
                    ),
                )
            ),
        )

        failed = await collect(fake, request())
        completed = await collect(fake, request())

        assert isinstance(failed[-1], GenerationFailed)
        assert failed[-1].error_code is ModelErrorCode.PROVIDER_UNAVAILABLE
        assert isinstance(completed[-1], GenerationCompleted)
        assert completed[-1].finish_reason is FinishReason.LENGTH

    asyncio.run(exercise())


def test_provider_rejects_profile_capability_seed_limits_and_exhaustion() -> None:
    async def assert_error(
        fake: ScriptedModelProvider,
        generation_request: GenerationRequest,
        expected: ModelErrorCode,
    ) -> None:
        with pytest.raises(ModelGatewayError) as failure:
            await collect(fake, generation_request)
        assert failure.value.code is expected

    async def exercise() -> None:
        fake = provider_with(success_script())
        await assert_error(
            fake,
            replace(request(), profile=ModelProfileId("missing")),
            ModelErrorCode.PROFILE_NOT_FOUND,
        )
        await assert_error(
            fake,
            replace(
                request(),
                required_capabilities=CAPABILITIES | frozenset({ModelCapability.STRUCTURED_OUTPUT}),
            ),
            ModelErrorCode.CAPABILITY_UNAVAILABLE,
        )
        await assert_error(
            fake,
            request(sampling=SamplingOptions(seed=42)),
            ModelErrorCode.CAPABILITY_UNAVAILABLE,
        )
        await assert_error(
            fake,
            request(limits=GenerationLimits(3_500, 1_000, 30.0)),
            ModelErrorCode.INVALID_REQUEST,
        )
        await collect(fake, request())
        await assert_error(fake, request(), ModelErrorCode.PROVIDER_FAILURE)

    asyncio.run(exercise())


def test_seed_is_accepted_when_the_profile_declares_capability() -> None:
    async def exercise() -> None:
        seeded_descriptor = descriptor(
            capabilities=CAPABILITIES | frozenset({ModelCapability.DETERMINISTIC_SEED})
        )
        fake = provider_with(success_script(), model_descriptor=seeded_descriptor)

        events = await collect(fake, request(sampling=SamplingOptions(seed=42)))

        assert isinstance(events[-1], GenerationCompleted)

    asyncio.run(exercise())


def test_provider_rejects_usage_beyond_request_limits() -> None:
    async def exercise() -> None:
        fake = provider_with(
            GenerationScript((Complete(GenerationUsage(10, 1)),)),
            GenerationScript((Complete(GenerationUsage(1, 10)),)),
        )
        bounded = request(limits=GenerationLimits(5, 5, 30.0))

        for _ in range(2):
            with pytest.raises(ModelGatewayError) as failure:
                await collect(fake, bounded)
            assert failure.value.code is ModelErrorCode.PROVIDER_FAILURE

    asyncio.run(exercise())


def test_successful_injected_wait_records_the_requested_delay() -> None:
    async def exercise() -> None:
        observed: list[float] = []

        async def sleeper(seconds: float) -> None:
            observed.append(seconds)

        fake = provider_with(
            GenerationScript(
                (
                    Wait(0.25),
                    Complete(GenerationUsage(1, 0)),
                )
            ),
            sleeper=sleeper,
        )

        await collect(fake, request())

        assert observed == [0.25]

    asyncio.run(exercise())


def test_sleeper_failure_is_normalized() -> None:
    async def exercise() -> None:
        async def sleeper(seconds: float) -> None:
            raise RuntimeError(f"synthetic sleeper failure at {seconds}")

        fake = provider_with(
            GenerationScript((Wait(0.25), Complete(GenerationUsage(1, 0)))),
            sleeper=sleeper,
        )

        with pytest.raises(ModelGatewayError) as failure:
            await collect(fake, request())
        assert failure.value.code is ModelErrorCode.PROVIDER_FAILURE
        assert "synthetic" not in failure.value.public_message

    asyncio.run(exercise())


class ControlledSleeper:
    """Event-controlled sleeper that records cancellation cleanup."""

    def __init__(self) -> None:
        self.started = asyncio.Event()
        self.release = asyncio.Event()
        self.cancelled = False

    async def __call__(self, seconds: float) -> None:
        assert seconds == 10.0
        self.started.set()
        try:
            await self.release.wait()
        except asyncio.CancelledError:
            self.cancelled = True
            raise


def test_cancellation_during_wait_cancels_and_drains_sleeper() -> None:
    async def exercise() -> None:
        sleeper = ControlledSleeper()
        fake = provider_with(
            GenerationScript((Wait(10.0), Complete(GenerationUsage(1, 0)))),
            sleeper=sleeper,
        )
        source = CancellationSource()
        generation = asyncio.create_task(collect(fake, request(), source))
        await sleeper.started.wait()

        source.cancel(CancellationReason.USER_REQUEST)

        with pytest.raises(ModelGatewayError) as failure:
            await generation
        assert failure.value.code is ModelErrorCode.CANCELLED
        assert sleeper.cancelled

    asyncio.run(exercise())


def test_task_cancellation_during_wait_cleans_up_helper_tasks() -> None:
    async def exercise() -> None:
        sleeper = ControlledSleeper()
        fake = provider_with(
            GenerationScript((Wait(10.0), Complete(GenerationUsage(1, 0)))),
            sleeper=sleeper,
        )
        generation = asyncio.create_task(collect(fake, request()))
        await sleeper.started.wait()

        generation.cancel()

        with pytest.raises(asyncio.CancelledError):
            await generation
        assert sleeper.cancelled

    asyncio.run(exercise())


def test_cancellation_between_steps_stops_before_next_delta() -> None:
    async def exercise() -> None:
        fake = provider_with(
            GenerationScript(
                (
                    EmitText("first"),
                    EmitText("second"),
                    Complete(GenerationUsage(1, 2)),
                )
            )
        )
        source = CancellationSource()
        stream: AsyncIterator[GenerationEvent] = fake.generate(request(), source.token)

        await anext(stream)
        first_delta = await anext(stream)
        source.cancel(CancellationReason.CLIENT_DISCONNECT)

        assert isinstance(first_delta, TokenDelta)
        assert first_delta.text == "first"
        with pytest.raises(ModelGatewayError) as failure:
            await anext(stream)
        assert failure.value.code is ModelErrorCode.CANCELLED

    asyncio.run(exercise())


def test_concurrent_calls_atomically_consume_distinct_scripts() -> None:
    async def exercise() -> None:
        fake = provider_with(success_script("one"), success_script("two"))

        results = await asyncio.gather(
            collect(fake, request()),
            collect(fake, request()),
        )

        deltas = {
            event.text for events in results for event in events if isinstance(event, TokenDelta)
        }
        assert deltas == {"one", "two"}
        assert len(fake.requests) == 2

    asyncio.run(exercise())
