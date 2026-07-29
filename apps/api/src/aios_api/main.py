"""API composition root and process entry point."""

from collections.abc import Sequence

import uvicorn
from fastapi import FastAPI

from aios_api import __version__
from aios_api.application.health import HealthService, ReadinessCheck
from aios_api.config import ApiSettings
from aios_api.errors import register_error_handlers
from aios_api.middleware.correlation import CorrelationIdMiddleware
from aios_api.routes.health import create_health_router


def create_app(
    *,
    settings: ApiSettings | None = None,
    readiness_checks: Sequence[ReadinessCheck] = (),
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
    application.add_middleware(CorrelationIdMiddleware)
    register_error_handlers(application)
    application.include_router(
        create_health_router(
            settings=resolved_settings,
            health_service=health_service,
        ),
        prefix="/api/v1",
    )
    return application


app = create_app()


def run() -> None:
    """Run the local development API server with validated loopback settings."""
    settings = ApiSettings()
    uvicorn.run(
        "aios_api.main:app",
        host=settings.api_host,
        port=settings.api_port,
        log_level=settings.log_level.lower(),
        reload=False,
    )
