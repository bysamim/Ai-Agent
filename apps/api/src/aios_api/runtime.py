"""Production-local API resource composition."""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI

from aios_ai_engine.capabilities import ModelCapability, ModelDescriptor, ModelProfileId
from aios_api.adapters.database_readiness import DatabaseReadinessCheck
from aios_api.application.conversations import ConversationApplication
from aios_api.config import ApiSettings
from aios_api.main import create_app
from aios_database.config import DatabaseSettings
from aios_database.engine import create_database_engine, create_session_factory
from aios_database.readiness import DatabaseReadinessProbe
from aios_model_runtime import OllamaModelProvider, OllamaProfile, OllamaRuntimeConfig


def create_runtime_app() -> FastAPI:
    """Compose lazy local database and model resources with shutdown cleanup."""
    settings = ApiSettings()
    engine = create_database_engine(DatabaseSettings())
    sessions = create_session_factory(engine)
    profile_id = ModelProfileId("balanced")
    descriptor = ModelDescriptor(
        profile_id,
        frozenset(
            {
                ModelCapability.CHAT,
                ModelCapability.STREAMING,
                ModelCapability.CANCELLATION,
                ModelCapability.DETERMINISTIC_SEED,
            }
        ),
        settings.chat_context_tokens,
        settings.chat_max_output_tokens,
    )
    runtime_config = OllamaRuntimeConfig(
        settings.ollama_base_url,
        (
            OllamaProfile(
                descriptor,
                settings.chat_model,
                settings.chat_model_digest,
            ),
        ),
    )
    # GenerationRequest owns the end-to-end timeout. Disabling httpx's five-second
    # default lets a cold local model finish loading on memory-constrained Macs.
    model_client = httpx.AsyncClient(
        base_url=runtime_config.base_url,
        timeout=None,
    )
    provider = OllamaModelProvider(runtime_config, client=model_client)
    conversations = ConversationApplication(sessions, provider, profile=profile_id)

    @asynccontextmanager
    async def lifespan(_application: FastAPI) -> AsyncIterator[None]:
        yield
        await model_client.aclose()
        await engine.dispose()

    application = create_app(
        settings=settings,
        readiness_checks=(DatabaseReadinessCheck(DatabaseReadinessProbe(engine)),),
        conversation_application=conversations,
    )
    application.router.lifespan_context = lifespan
    return application
