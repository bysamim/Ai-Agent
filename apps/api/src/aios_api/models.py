"""Public API response contracts."""

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class ApiModel(BaseModel):
    """Base policy for public response models."""

    model_config = ConfigDict(extra="forbid", frozen=True)


class HealthCheckResponse(ApiModel):
    """One readiness dependency result."""

    name: str
    status: Literal["ready", "not_ready"]
    message: str


class HealthResponse(ApiModel):
    """Liveness or readiness response."""

    status: Literal["ok", "ready", "not_ready"]
    service: str
    version: str
    checks: tuple[HealthCheckResponse, ...] = ()


class ErrorDetail(ApiModel):
    """Stable public error information."""

    code: str
    message: str
    correlation_id: str
    details: Any | None = None


class ErrorResponse(ApiModel):
    """Top-level public error envelope."""

    error: ErrorDetail


class ReadinessUnavailableResponse(HealthResponse):
    """Documented response used when a required dependency is unavailable."""

    status: Literal["not_ready"] = "not_ready"
    checks: tuple[HealthCheckResponse, ...] = Field(min_length=1)
