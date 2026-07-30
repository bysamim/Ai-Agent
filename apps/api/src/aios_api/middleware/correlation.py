"""Validated request correlation identifiers."""

from collections.abc import Awaitable, Callable
from contextvars import ContextVar, Token
from uuid import UUID, uuid4

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

from aios_observability.context import bind_correlation_id

CORRELATION_HEADER = "X-Correlation-ID"
_correlation_id: ContextVar[str | None] = ContextVar("correlation_id", default=None)


def normalize_correlation_id(value: str | None) -> str:
    """Reuse canonical UUIDs and replace every other caller value."""
    if value is not None:
        try:
            parsed = UUID(value)
        except ValueError:
            pass
        else:
            if str(parsed) == value.lower():
                return str(parsed)
    return str(uuid4())


def get_correlation_id() -> str | None:
    """Return the identifier bound to the current request context."""
    return _correlation_id.get()


class CorrelationIdMiddleware(BaseHTTPMiddleware):
    """Bind one validated correlation identifier to every request."""

    async def dispatch(
        self,
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        correlation_id = normalize_correlation_id(request.headers.get(CORRELATION_HEADER))
        request.state.correlation_id = correlation_id
        token: Token[str | None] = _correlation_id.set(correlation_id)
        try:
            with bind_correlation_id(correlation_id):
                response = await call_next(request)
            response.headers[CORRELATION_HEADER] = correlation_id
            return response
        finally:
            _correlation_id.reset(token)
