"""HTTP boundary observability without request content."""

import logging
from collections.abc import Awaitable, Callable
from time import perf_counter

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

from aios_observability.logging import log_event

logger = logging.getLogger(__name__)


class RequestObservabilityMiddleware(BaseHTTPMiddleware):
    """Emit safe completion and failure events for HTTP requests."""

    async def dispatch(
        self,
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        started = perf_counter()
        try:
            response = await call_next(request)
        except Exception as error:
            log_event(
                logger,
                logging.ERROR,
                "api.request.failed",
                outcome="failure",
                duration_ms=(perf_counter() - started) * 1000,
                details={
                    "method": request.method,
                    "exception_type": type(error).__name__,
                },
            )
            raise
        log_event(
            logger,
            logging.INFO,
            "api.request.completed",
            outcome="success" if response.status_code < 500 else "failure",
            duration_ms=(perf_counter() - started) * 1000,
            details={
                "method": request.method,
                "status_code": response.status_code,
            },
        )
        return response
