"""API composition root and process entry point."""

import logging
from collections.abc import Sequence

import uvicorn
from fastapi import FastAPI

from aios_api import __version__
from aios_api.application.conversations import ConversationApplication
from aios_api.application.health import HealthService, ReadinessCheck
from aios_api.config import ApiSettings
from aios_api.errors import register_error_handlers
from aios_api.middleware.correlation import CorrelationIdMiddleware
from aios_api.middleware.observability import RequestObservabilityMiddleware
from aios_api.routes.conversations import create_conversation_router
from aios_api.routes.health import create_health_router
from aios_observability.build import BuildMetadata
from aios_observability.logging import configure_logging, log_event


def create_app(
    *,
    settings: ApiSettings | None = None,
    readiness_checks: Sequence[ReadinessCheck] = (),
    conversation_application: ConversationApplication | None = None,
) -> FastAPI:
    """Compose the API without opening connections or starting a server."""
    resolved_settings = settings or ApiSettings()
    health_service = HealthService(tuple(readiness_checks))

    application = FastAPI(
        title="AI-OS API",
        summary="Local-first AI operating system API",
        version=__version__,
        docs_url="/docs",
        redoc_url=None,
        openapi_url="/openapi.json",
    )
    application.state.settings = resolved_settings
    application.add_middleware(RequestObservabilityMiddleware)
    application.add_middleware(CorrelationIdMiddleware)
    register_error_handlers(application)
    application.include_router(
        create_health_router(
            settings=resolved_settings,
            health_service=health_service,
        ),
        prefix="/api/v1",
    )
    application.include_router(
        create_conversation_router(conversation_application),
        prefix="/api/v1",
    )
    return application


app = create_app()


def run() -> None:
    """Run the local development API server with validated loopback settings."""
    settings = ApiSettings()
    configure_logging(service=settings.service_name, level=settings.log_level)
    build = BuildMetadata.collect_from_environment(
        service=settings.service_name,
        version=__version__,
    )
    log_event(
        logging.getLogger(__name__),
        logging.INFO,
        "api.starting",
        details={"build": build.as_dict(), "settings": settings.safe_summary()},
    )
    uvicorn.run(
        "aios_api.runtime:create_runtime_app",
        factory=True,
        host=settings.api_host,
        port=settings.api_port,
        log_level=settings.log_level.lower(),
        log_config=None,
        access_log=False,
        reload=False,
    )
