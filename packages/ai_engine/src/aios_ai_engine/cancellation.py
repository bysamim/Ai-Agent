"""Cooperative cancellation source and read-only token."""

from __future__ import annotations

import asyncio
import threading
from dataclasses import dataclass
from enum import StrEnum

from aios_ai_engine.errors import ModelErrorCode, ModelGatewayError


class CancellationReason(StrEnum):
    """Normalized reason for stopping generation."""

    USER_REQUEST = "user_request"
    CLIENT_DISCONNECT = "client_disconnect"
    DEADLINE = "deadline"
    SERVICE_SHUTDOWN = "service_shutdown"
    RESOURCE_PRESSURE = "resource_pressure"


@dataclass(slots=True)
class _CancellationState:
    event: asyncio.Event
    lock: threading.Lock
    reason: CancellationReason | None = None


class CancellationToken:
    """Read-only cooperative cancellation view passed to a gateway/provider."""

    __slots__ = ("_state",)

    def __init__(self, state: _CancellationState) -> None:
        self._state = state

    @property
    def is_cancelled(self) -> bool:
        """Return whether cancellation has been requested."""
        return self._state.event.is_set()

    @property
    def reason(self) -> CancellationReason | None:
        """Return the first cancellation reason, if requested."""
        with self._state.lock:
            return self._state.reason

    async def wait(self) -> CancellationReason:
        """Wait for cancellation and return its stable reason."""
        await self._state.event.wait()
        reason = self.reason
        if reason is None:  # pragma: no cover - defensive invariant
            raise RuntimeError("cancelled token has no reason")
        return reason

    def raise_if_cancelled(self) -> None:
        """Raise the safe normalized cancellation error when requested."""
        if self.is_cancelled:
            raise ModelGatewayError(ModelErrorCode.CANCELLED)


class CancellationSource:
    """Owner that may request cancellation exactly once."""

    __slots__ = ("_state", "_token")

    def __init__(self) -> None:
        self._state = _CancellationState(asyncio.Event(), threading.Lock())
        self._token = CancellationToken(self._state)

    @property
    def token(self) -> CancellationToken:
        """Return the stable read-only token."""
        return self._token

    def cancel(self, reason: CancellationReason) -> bool:
        """Request cancellation; return true only for the first request."""
        with self._state.lock:
            if self._state.reason is not None:
                return False
            self._state.reason = reason
            self._state.event.set()
            return True
