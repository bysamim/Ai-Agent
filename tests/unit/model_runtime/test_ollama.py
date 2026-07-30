"""Deterministic tests for the Ollama streaming adapter."""

from __future__ import annotations

import asyncio
import json
from collections.abc import AsyncIterator, Callable
from dataclasses import replace
from uuid import uuid4

import httpx
import pytest

from aios_ai_engine.cancellation import CancellationReason, CancellationSource
from aios_ai_engine.capabilities import ModelCapability, ModelDescriptor, ModelProfileId
from aios_ai_engine.errors import ModelErrorCode, ModelGatewayError
from aios_ai_engine.events import (
    FinishReason,
    GenerationCompleted,
    GenerationEvent,
    GenerationFailed,
    GenerationStarted,
    TokenDelta,
)
from aios_ai_engine.requests import (
    ChatMessage,
    GenerationLimits,
    GenerationRequest,
    MessageRole,
    SamplingOptions,
)
from aios_model_runtime import OllamaModelProvider, OllamaProfile, OllamaRuntimeConfig
from tests.conformance.ai_engine.provider import (
    ProviderConformanceCase,
    run_provider_conformance,
)

PROFILE = ModelProfileId("balanced")
CAPABILITIES = frozenset(
    {
        ModelCapability.CHAT,
        ModelCapability.STREAMING,
        ModelCapability.CANCELLATION,
        ModelCapability.DETERMINISTIC_SEED,
    }
)
DESCRIPTOR = ModelDescriptor(PROFILE, CAPABILITIES, 8_192, 2_048)
DIGEST = "2a654d98e6fba55d452b7043684e9b57a947e393bbffa62485a7aac05ee4eefd"


def generation_request(
    *,
    limits: GenerationLimits | None = None,
    sampling: SamplingOptions | None = None,
) -> GenerationRequest:
    return GenerationRequest(
        uuid4(),
        PROFILE,
        (
            ChatMessage(MessageRole.SYSTEM, "system instruction"),
            ChatMessage(MessageRole.USER, "private prompt"),
        ),
        limits or GenerationLimits(4_096, 512, 30.0),
        sampling or SamplingOptions(seed=42),
    )


def success_body(
    *,
    done_reason: str = "stop",
    input_tokens: int = 10,
    output_tokens: int = 2,
) -> bytes:
    chunks = (
        {"message": {"content": "local "}, "done": False},
        {"message": {"content": ""}, "done": False},
        {
            "message": {"content": "answer"},
            "done": True,
            "done_reason": done_reason,
            "prompt_eval_count": input_tokens,
            "eval_count": output_tokens,
        },
    )
    return b"\n".join(json.dumps(chunk).encode() for chunk in chunks)


def provider(
    handler: Callable[[httpx.Request], httpx.Response],
) -> tuple[OllamaModelProvider, httpx.AsyncClient]:
    runtime = OllamaRuntimeConfig(
        "http://127.0.0.1:11434",
        (OllamaProfile(DESCRIPTOR, "qwen3.5:4b", DIGEST),),
    )
    client = httpx.AsyncClient(
        transport=httpx.MockTransport(handler),
        base_url=runtime.base_url,
    )
    return OllamaModelProvider(runtime, client=client), client


async def collect(
    adapter: OllamaModelProvider,
    request: GenerationRequest,
    source: CancellationSource | None = None,
) -> list[GenerationEvent]:
    cancellation = source or CancellationSource()
    return [event async for event in adapter.generate(request, cancellation.token)]


def test_adapter_passes_shared_provider_conformance() -> None:
    def factory() -> ProviderConformanceCase:
        adapter, _ = provider(lambda request: httpx.Response(200, content=success_body()))
        return ProviderConformanceCase(adapter, generation_request(), DESCRIPTOR)

    asyncio.run(run_provider_conformance(factory))


def test_success_maps_payload_deltas_usage_and_length() -> None:
    captured: list[dict[str, object]] = []

    def handler(request: httpx.Request) -> httpx.Response:
        captured.append(json.loads(request.content))
        return httpx.Response(
            200,
            content=b"\n" + success_body(done_reason="length"),
        )

    async def exercise() -> None:
        adapter, client = provider(handler)
        request = generation_request()
        events = await collect(adapter, request)
        await client.aclose()

        assert isinstance(events[0], GenerationStarted)
        assert [event.text for event in events if isinstance(event, TokenDelta)] == [
            "local ",
            "answer",
        ]
        terminal = events[-1]
        assert isinstance(terminal, GenerationCompleted)
        assert terminal.finish_reason is FinishReason.LENGTH
        assert terminal.usage.input_tokens == 10
        assert terminal.usage.output_tokens == 2
        assert [event.sequence for event in events] == list(range(len(events)))

        payload = captured[0]
        assert payload["model"] == "qwen3.5:4b"
        assert payload["think"] is False
        assert payload["stream"] is True
        assert payload["keep_alive"] == "5m"
        assert payload["messages"] == [
            {"role": "system", "content": "system instruction"},
            {"role": "user", "content": "private prompt"},
        ]
        assert payload["options"] == {
            "num_ctx": 8192,
            "num_predict": 512,
            "temperature": 0.7,
            "top_p": 0.9,
            "seed": 42,
        }

    asyncio.run(exercise())


def test_optional_seed_is_omitted_and_unknown_profile_is_rejected() -> None:
    async def exercise() -> None:
        captured: list[dict[str, object]] = []

        def handler(request: httpx.Request) -> httpx.Response:
            captured.append(json.loads(request.content))
            return httpx.Response(200, content=success_body())

        adapter, client = provider(handler)
        await collect(adapter, generation_request(sampling=SamplingOptions()))
        assert "seed" not in captured[0]["options"]  # type: ignore[operator]
        with pytest.raises(ModelGatewayError) as failure:
            await adapter.describe(ModelProfileId("missing"))
        assert failure.value.code is ModelErrorCode.PROFILE_NOT_FOUND
        await client.aclose()

    asyncio.run(exercise())


def test_adapter_closes_only_the_client_it_owns() -> None:
    async def exercise() -> None:
        runtime = OllamaRuntimeConfig(
            "http://127.0.0.1:11434",
            (OllamaProfile(DESCRIPTOR, "qwen3.5:4b", DIGEST),),
        )
        owned = OllamaModelProvider(runtime)
        await owned.aclose()

        injected = httpx.AsyncClient(base_url=runtime.base_url)
        adapter = OllamaModelProvider(runtime, client=injected)
        await adapter.aclose()
        assert not injected.is_closed
        await injected.aclose()

    asyncio.run(exercise())


def test_request_validation_happens_before_transport() -> None:
    async def exercise() -> None:
        calls = 0

        def handler(request: httpx.Request) -> httpx.Response:
            nonlocal calls
            calls += 1
            return httpx.Response(200, content=success_body())

        adapter, client = provider(handler)
        unsupported = replace(
            generation_request(),
            required_capabilities=CAPABILITIES | frozenset({ModelCapability.STRUCTURED_OUTPUT}),
        )
        excessive = generation_request(limits=GenerationLimits(7_000, 2_000, 30.0))
        unknown = replace(generation_request(), profile=ModelProfileId("missing"))

        for request, expected in (
            (unsupported, ModelErrorCode.CAPABILITY_UNAVAILABLE),
            (excessive, ModelErrorCode.INVALID_REQUEST),
            (unknown, ModelErrorCode.PROFILE_NOT_FOUND),
        ):
            with pytest.raises(ModelGatewayError) as failure:
                await collect(adapter, request)
            assert failure.value.code is expected

        descriptor_without_seed = replace(
            DESCRIPTOR,
            capabilities=CAPABILITIES - frozenset({ModelCapability.DETERMINISTIC_SEED}),
        )
        runtime = OllamaRuntimeConfig(
            "http://127.0.0.1:11434",
            (
                OllamaProfile(
                    descriptor_without_seed,
                    "qwen3.5:4b",
                    DIGEST,
                ),
            ),
        )
        seedless_adapter = OllamaModelProvider(runtime, client=client)
        with pytest.raises(ModelGatewayError) as failure:
            await collect(seedless_adapter, generation_request())
        assert failure.value.code is ModelErrorCode.CAPABILITY_UNAVAILABLE
        assert calls == 0
        await client.aclose()

    asyncio.run(exercise())


@pytest.mark.parametrize(
    ("status", "expected"),
    [
        (400, ModelErrorCode.PROVIDER_FAILURE),
        (404, ModelErrorCode.PROVIDER_UNAVAILABLE),
        (429, ModelErrorCode.RESOURCE_EXHAUSTED),
        (500, ModelErrorCode.PROVIDER_UNAVAILABLE),
    ],
)
def test_http_statuses_are_normalized(status: int, expected: ModelErrorCode) -> None:
    async def exercise() -> None:
        adapter, client = provider(
            lambda request: httpx.Response(status, json={"error": "private detail"})
        )
        events = await collect(adapter, generation_request())
        await client.aclose()
        assert isinstance(events[-1], GenerationFailed)
        assert events[-1].error_code is expected
        assert "private detail" not in repr(events[-1])

    asyncio.run(exercise())


@pytest.mark.parametrize(
    "body",
    [
        b"not-json",
        b"[]",
        b'{"error":"private provider error"}',
        b'{"message":[],"done":false}',
        b'{"message":{"content":1},"done":false}',
        b'{"message":{"content":""},"done":"yes"}',
        b'{"message":{"content":""},"done":true,"done_reason":"other","prompt_eval_count":1,"eval_count":1}',
        b'{"message":{"content":""},"done":true,"done_reason":"stop","prompt_eval_count":true,"eval_count":1}',
        b'{"message":{"content":""},"done":true,"done_reason":"stop","prompt_eval_count":9999,"eval_count":1}',
        b"",
    ],
)
def test_malformed_streams_are_safe_failures(body: bytes) -> None:
    async def exercise() -> None:
        adapter, client = provider(lambda request: httpx.Response(200, content=body))
        events = await collect(adapter, generation_request())
        await client.aclose()
        assert isinstance(events[-1], GenerationFailed)
        assert events[-1].error_code is ModelErrorCode.PROVIDER_FAILURE

    asyncio.run(exercise())


@pytest.mark.parametrize(
    ("error", "expected"),
    [
        (httpx.ConnectError("private"), ModelErrorCode.PROVIDER_UNAVAILABLE),
        (httpx.ReadError("private"), ModelErrorCode.PROVIDER_UNAVAILABLE),
        (httpx.PoolTimeout("private"), ModelErrorCode.RESOURCE_EXHAUSTED),
    ],
)
def test_transport_errors_are_normalized(
    error: httpx.HTTPError,
    expected: ModelErrorCode,
) -> None:
    async def exercise() -> None:
        def handler(request: httpx.Request) -> httpx.Response:
            raise error

        adapter, client = provider(handler)
        events = await collect(adapter, generation_request())
        await client.aclose()
        assert isinstance(events[-1], GenerationFailed)
        assert events[-1].error_code is expected
        assert "private" not in repr(events[-1])

    asyncio.run(exercise())


class BlockingStream(httpx.AsyncByteStream):
    """Stream that blocks until cancelled and records cleanup."""

    def __init__(self) -> None:
        self.entered = asyncio.Event()
        self.closed = False

    async def __aiter__(self) -> AsyncIterator[bytes]:
        self.entered.set()
        await asyncio.Event().wait()
        yield b""  # pragma: no cover - unreachable cancellation sentinel

    async def aclose(self) -> None:
        self.closed = True


def test_midstream_cancellation_interrupts_read_and_closes_response() -> None:
    async def exercise() -> None:
        stream = BlockingStream()
        adapter, client = provider(lambda request: httpx.Response(200, stream=stream))
        source = CancellationSource()
        iterator = adapter.generate(generation_request(), source.token)
        assert isinstance(await anext(iterator), GenerationStarted)
        blocked_read: asyncio.Future[GenerationEvent] = asyncio.ensure_future(anext(iterator))
        await stream.entered.wait()
        source.cancel(CancellationReason.USER_REQUEST)
        with pytest.raises(ModelGatewayError) as failure:
            await blocked_read
        assert failure.value.code is ModelErrorCode.CANCELLED
        assert stream.closed
        await client.aclose()

    asyncio.run(exercise())


def test_whole_request_timeout_closes_response() -> None:
    async def exercise() -> None:
        stream = BlockingStream()
        adapter, client = provider(lambda request: httpx.Response(200, stream=stream))
        request = generation_request(limits=GenerationLimits(4_096, 512, 0.01))
        events = await collect(adapter, request)
        assert isinstance(events[-1], GenerationFailed)
        assert events[-1].error_code is ModelErrorCode.TIMEOUT
        assert stream.closed
        await client.aclose()

    asyncio.run(exercise())
