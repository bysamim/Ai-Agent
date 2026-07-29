"""Cooperative worker shutdown signal."""

import asyncio


class ShutdownSignal:
    """Idempotent process-local shutdown request."""

    def __init__(self) -> None:
        self._event = asyncio.Event()
        self._reason: str | None = None

    @property
    def requested(self) -> bool:
        """Return whether shutdown has been requested."""
        return self._event.is_set()

    @property
    def reason(self) -> str | None:
        """Return the first shutdown reason."""
        return self._reason

    def request(self, reason: str) -> bool:
        """Request shutdown once and report whether this call won."""
        if self._event.is_set():
            return False
        self._reason = reason
        self._event.set()
        return True

    async def wait(self) -> str:
        """Wait until shutdown and return its reason."""
        await self._event.wait()
        if self._reason is None:
            message = "shutdown event set without a reason"
            raise RuntimeError(message)
        return self._reason
