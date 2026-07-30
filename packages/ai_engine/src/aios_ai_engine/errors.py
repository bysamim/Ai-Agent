"""Safe normalized model gateway errors."""

from __future__ import annotations

from enum import StrEnum


class ModelErrorCode(StrEnum):
    """Stable application-facing model error categories."""

    PROFILE_NOT_FOUND = "profile_not_found"
    CAPABILITY_UNAVAILABLE = "capability_unavailable"
    INVALID_REQUEST = "invalid_request"
    RESOURCE_EXHAUSTED = "resource_exhausted"
    TIMEOUT = "timeout"
    CANCELLED = "cancelled"
    PROVIDER_UNAVAILABLE = "provider_unavailable"
    PROVIDER_FAILURE = "provider_failure"


_PUBLIC_MESSAGES: dict[ModelErrorCode, str] = {
    ModelErrorCode.PROFILE_NOT_FOUND: "The requested model profile is unavailable.",
    ModelErrorCode.CAPABILITY_UNAVAILABLE: "The model profile cannot perform this request.",
    ModelErrorCode.INVALID_REQUEST: "The model request is invalid.",
    ModelErrorCode.RESOURCE_EXHAUSTED: "Local model capacity is temporarily unavailable.",
    ModelErrorCode.TIMEOUT: "The model request exceeded its time limit.",
    ModelErrorCode.CANCELLED: "The model request was cancelled.",
    ModelErrorCode.PROVIDER_UNAVAILABLE: "The local model service is unavailable.",
    ModelErrorCode.PROVIDER_FAILURE: "The local model request failed.",
}

_RETRYABLE_CODES = frozenset(
    {
        ModelErrorCode.RESOURCE_EXHAUSTED,
        ModelErrorCode.TIMEOUT,
        ModelErrorCode.PROVIDER_UNAVAILABLE,
        ModelErrorCode.PROVIDER_FAILURE,
    }
)


class ModelGatewayError(Exception):
    """Normalized failure that cannot contain an arbitrary provider message."""

    __slots__ = ("code",)

    def __init__(self, code: ModelErrorCode) -> None:
        self.code = code
        super().__init__(_PUBLIC_MESSAGES[code])

    @property
    def public_message(self) -> str:
        """Return the fixed safe message for public surfaces."""
        return _PUBLIC_MESSAGES[self.code]

    @property
    def retryable(self) -> bool:
        """Return whether policy permits a bounded retry."""
        return self.code in _RETRYABLE_CODES
