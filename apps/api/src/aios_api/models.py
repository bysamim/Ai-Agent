"""Public API response contracts."""

from datetime import datetime
from typing import Any, Literal
from uuid import UUID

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


class CreateConversationRequest(ApiModel):
    """Create-conversation input."""

    title: str = Field(default="New conversation", min_length=1, max_length=200)


class RenameConversationRequest(ApiModel):
    """Rename-conversation input."""

    title: str = Field(min_length=1, max_length=200)


class SendMessageRequest(ApiModel):
    """One bounded confidential user message."""

    content: str = Field(min_length=1, max_length=100_000, repr=False)


class ConversationResponse(ApiModel):
    """Conversation summary."""

    id: UUID
    title: str
    created_at: datetime
    updated_at: datetime


class MessageResponse(ApiModel):
    """One ordered conversation message."""

    id: UUID
    position: int
    role: Literal["system", "user", "assistant"]
    content: str = Field(repr=False)
    created_at: datetime


class ConversationDetailResponse(ConversationResponse):
    """Conversation with complete ordered history."""

    messages: tuple[MessageResponse, ...]


class ConversationListResponse(ApiModel):
    """Bounded conversation list."""

    items: tuple[ConversationResponse, ...]
