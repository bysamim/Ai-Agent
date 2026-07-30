"""Async streaming adapter for the local Ollama API."""

from __future__ import annotations

import asyncio
import json
from collections.abc import AsyncIterator, Awaitable, Mapping
from typing import Any, TypeVar

import httpx

from aios_ai_engine.cancellation import CancellationToken
from aios_ai_engine.capabilities import ModelCapability, ModelDescriptor, ModelProfileId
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
from aios_model_runtime.config import OllamaProfile, OllamaRuntimeConfig

_Result = TypeVar("_Result")


class _ProviderProtocolError(Exception):
    """Internal marker for malformed or unsafe provider output."""


class OllamaModelProvider:
    """Translate the model-provider port to Ollama's local streaming API."""

    __slots__ = ("_client", "_owns_client", "_profiles")

    def __init__(
        self,
        config: OllamaRuntimeConfig,
        *,
        client: httpx.AsyncClient | None = None,
    ) -> None:
        self._profiles = config.profile_map()
        self._client = client or httpx.AsyncClient(base_url=config.base_url)
        self._owns_client = client is None

    async def aclose(self) -> None:
        """Close the internally created client without owning injected clients."""
        if self._owns_client:
            await self._client.aclose()

    async def describe(self, profile: ModelProfileId) -> ModelDescriptor:
        """Return configured provider-neutral model metadata."""
        try:
            return self._profiles[profile].descriptor
        except KeyError as error:
            raise ModelGatewayError(ModelErrorCode.PROFILE_NOT_FOUND) from error

    def generate(
        self,
        request: GenerationRequest,
        cancellation: CancellationToken,
    ) -> AsyncIterator[GenerationEvent]:
        """Stream normalized events from Ollama."""
        return self._generate(request, cancellation)

    async def _generate(
        self,
        request: GenerationRequest,
        cancellation: CancellationToken,
    ) -> AsyncIterator[GenerationEvent]:
        cancellation.raise_if_cancelled()
        profile = self._profile(request.profile)
        self._validate_request(request, profile.descriptor)

        sequence = 0
        yield GenerationStarted(request.request_id, sequence, request.profile)
        sequence += 1

        response: httpx.Response | None = None
        try:
            async with asyncio.timeout(request.limits.timeout_seconds):
                http_request = self._client.build_request(
                    "POST",
                    "/api/chat",
                    json=self._payload(request, profile),
                )
                response = await self._wait_or_cancel(
                    self._client.send(http_request, stream=True),
                    cancellation,
                )
                self._raise_for_status(response)

                lines = response.aiter_lines()
                while True:
                    try:
                        line = await self._wait_or_cancel(anext(lines), cancellation)
                    except StopAsyncIteration:
                        break
                    if not line:
                        continue
                    chunk = self._decode_chunk(line)
                    content = self._content(chunk)
                    if content:
                        yield TokenDelta(request.request_id, sequence, content)
                        sequence += 1
                    if self._is_done(chunk):
                        usage = self._usage(chunk, request)
                        yield GenerationCompleted(
                            request.request_id,
                            sequence,
                            self._finish_reason(chunk),
                            usage,
                        )
                        return
                raise _ProviderProtocolError
        except ModelGatewayError:
            raise
        except TimeoutError:
            yield GenerationFailed(request.request_id, sequence, ModelErrorCode.TIMEOUT)
        except httpx.PoolTimeout:
            yield GenerationFailed(
                request.request_id,
                sequence,
                ModelErrorCode.RESOURCE_EXHAUSTED,
            )
        except (httpx.ConnectError, httpx.NetworkError):
            yield GenerationFailed(
                request.request_id,
                sequence,
                ModelErrorCode.PROVIDER_UNAVAILABLE,
            )
        except (httpx.HTTPError, _ProviderProtocolError, json.JSONDecodeError, TypeError):
            yield GenerationFailed(
                request.request_id,
                sequence,
                ModelErrorCode.PROVIDER_FAILURE,
            )
        finally:
            if response is not None:
                await response.aclose()

    def _profile(self, profile: ModelProfileId) -> OllamaProfile:
        try:
            return self._profiles[profile]
        except KeyError as error:
            raise ModelGatewayError(ModelErrorCode.PROFILE_NOT_FOUND) from error

    @staticmethod
    def _validate_request(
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
    def _payload(request: GenerationRequest, profile: OllamaProfile) -> dict[str, object]:
        options: dict[str, object] = {
            "num_ctx": profile.descriptor.context_window_tokens,
            "num_predict": request.limits.max_output_tokens,
            "temperature": request.sampling.temperature,
            "top_p": request.sampling.top_p,
        }
        if request.sampling.seed is not None:
            options["seed"] = request.sampling.seed
        return {
            "model": profile.model,
            "messages": [
                {"role": message.role.value, "content": message.content}
                for message in request.messages
            ],
            "stream": True,
            "think": profile.think,
            "keep_alive": profile.keep_alive,
            "options": options,
        }

    @staticmethod
    def _raise_for_status(response: httpx.Response) -> None:
        if response.status_code < 400:
            return
        if response.status_code == 429:
            raise httpx.PoolTimeout("capacity unavailable", request=response.request)
        if response.status_code >= 500 or response.status_code == 404:
            raise httpx.ConnectError("provider unavailable", request=response.request)
        raise _ProviderProtocolError

    @staticmethod
    def _decode_chunk(line: str) -> Mapping[str, Any]:
        chunk = json.loads(line)
        if not isinstance(chunk, dict) or chunk.get("error") is not None:
            raise _ProviderProtocolError
        return chunk

    @staticmethod
    def _content(chunk: Mapping[str, Any]) -> str:
        message = chunk.get("message")
        if not isinstance(message, dict):
            raise _ProviderProtocolError
        content = message.get("content", "")
        if not isinstance(content, str):
            raise _ProviderProtocolError
        return content

    @staticmethod
    def _is_done(chunk: Mapping[str, Any]) -> bool:
        done = chunk.get("done", False)
        if not isinstance(done, bool):
            raise _ProviderProtocolError
        return done

    @staticmethod
    def _finish_reason(chunk: Mapping[str, Any]) -> FinishReason:
        reason = chunk.get("done_reason")
        if reason == "stop":
            return FinishReason.STOP
        if reason == "length":
            return FinishReason.LENGTH
        raise _ProviderProtocolError

    @staticmethod
    def _usage(
        chunk: Mapping[str, Any],
        request: GenerationRequest,
    ) -> GenerationUsage:
        input_tokens = chunk.get("prompt_eval_count")
        output_tokens = chunk.get("eval_count")
        if (
            not isinstance(input_tokens, int)
            or isinstance(input_tokens, bool)
            or not isinstance(output_tokens, int)
            or isinstance(output_tokens, bool)
            or input_tokens < 0
            or output_tokens < 0
            or input_tokens > request.limits.max_input_tokens
            or output_tokens > request.limits.max_output_tokens
        ):
            raise _ProviderProtocolError
        return GenerationUsage(input_tokens, output_tokens)

    @staticmethod
    async def _wait_or_cancel(
        operation: Awaitable[_Result],
        cancellation: CancellationToken,
    ) -> _Result:
        operation_task = asyncio.ensure_future(operation)
        cancellation_task = asyncio.create_task(cancellation.wait())
        try:
            done, _ = await asyncio.wait(
                {operation_task, cancellation_task},
                return_when=asyncio.FIRST_COMPLETED,
            )
            if cancellation_task in done:
                operation_task.cancel()
                await asyncio.gather(operation_task, return_exceptions=True)
                cancellation.raise_if_cancelled()
            cancellation_task.cancel()
            await asyncio.gather(cancellation_task, return_exceptions=True)
            return await operation_task
        finally:
            for task in (operation_task, cancellation_task):
                if not task.done():
                    task.cancel()
            await asyncio.gather(
                operation_task,
                cancellation_task,
                return_exceptions=True,
            )
