"""Explicit opt-in smoke test against the pinned local model."""

from __future__ import annotations

import asyncio
import os
from uuid import uuid4

import httpx
import pytest

from aios_ai_engine.cancellation import CancellationSource
from aios_ai_engine.capabilities import ModelCapability, ModelDescriptor, ModelProfileId
from aios_ai_engine.events import EventSequenceValidator, TokenDelta
from aios_ai_engine.requests import (
    ChatMessage,
    GenerationLimits,
    GenerationRequest,
    MessageRole,
    SamplingOptions,
)
from aios_model_runtime import OllamaModelProvider, OllamaProfile, OllamaRuntimeConfig

pytestmark = pytest.mark.live_model


@pytest.mark.skipif(
    os.getenv("AIOS_RUN_LIVE_MODEL_TESTS") != "1",
    reason="requires explicit local model opt-in",
)
def test_pinned_local_model_streams_a_valid_response() -> None:
    async def exercise() -> None:
        profile = ModelProfileId("balanced")
        descriptor = ModelDescriptor(
            profile,
            frozenset(
                {
                    ModelCapability.CHAT,
                    ModelCapability.STREAMING,
                    ModelCapability.CANCELLATION,
                    ModelCapability.DETERMINISTIC_SEED,
                }
            ),
            8_192,
            2_048,
        )
        runtime = OllamaRuntimeConfig(
            "http://127.0.0.1:11434",
            (
                OllamaProfile(
                    descriptor,
                    "qwen3.5:4b",
                    "2a654d98e6fba55d452b7043684e9b57a947e393bbffa62485a7aac05ee4eefd",
                ),
            ),
        )
        async with httpx.AsyncClient(base_url=runtime.base_url) as client:
            tags = (await client.get("/api/tags")).raise_for_status().json()
            installed = {model["name"]: model["digest"] for model in tags["models"]}
            assert installed["qwen3.5:4b"] == (
                "2a654d98e6fba55d452b7043684e9b57a947e393bbffa62485a7aac05ee4eefd"
            )
            adapter = OllamaModelProvider(runtime, client=client)
            request = GenerationRequest(
                uuid4(),
                profile,
                (ChatMessage(MessageRole.USER, "Reply only: LIVE_OK"),),
                GenerationLimits(128, 16, 30.0),
                SamplingOptions(temperature=0, seed=42),
            )
            events = [
                event
                async for event in adapter.generate(
                    request,
                    CancellationSource().token,
                )
            ]
        validator = EventSequenceValidator()
        for event in events:
            validator.accept(event)
        validator.require_complete()
        assert (
            "".join(event.text for event in events if isinstance(event, TokenDelta)).strip()
            == "LIVE_OK"
        )

    asyncio.run(exercise())
