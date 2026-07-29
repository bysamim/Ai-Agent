"""Liveness and readiness HTTP routes."""

from http import HTTPStatus

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from aios_api import __version__
from aios_api.application.health import HealthService
from aios_api.config import ApiSettings
from aios_api.models import (
    HealthCheckResponse,
    HealthResponse,
    ReadinessUnavailableResponse,
)


def create_health_router(
    *,
    settings: ApiSettings,
    health_service: HealthService,
) -> APIRouter:
    """Create health routes with explicit dependencies."""
    router = APIRouter(prefix="/health", tags=["health"])

    @router.get(
        "/live",
        response_model=HealthResponse,
        operation_id="get_liveness",
        summary="Check API process liveness",
    )
    async def liveness() -> HealthResponse:
        return HealthResponse(
            status="ok",
            service=settings.service_name,
            version=__version__,
        )

    @router.get(
        "/ready",
        response_model=HealthResponse,
        responses={
            HTTPStatus.SERVICE_UNAVAILABLE: {
                "model": ReadinessUnavailableResponse,
                "description": "A required dependency is unavailable",
            }
        },
        operation_id="get_readiness",
        summary="Check required dependency readiness",
    )
    async def readiness() -> HealthResponse | JSONResponse:
        report = await health_service.readiness()
        checks = tuple(
            HealthCheckResponse(
                name=result.name,
                status="ready" if result.ready else "not_ready",
                message=result.message,
            )
            for result in report.checks
        )
        response = HealthResponse(
            status="ready" if report.ready else "not_ready",
            service=settings.service_name,
            version=__version__,
            checks=checks,
        )
        if report.ready:
            return response
        return JSONResponse(
            status_code=HTTPStatus.SERVICE_UNAVAILABLE,
            content=response.model_dump(mode="json"),
        )

    return router
