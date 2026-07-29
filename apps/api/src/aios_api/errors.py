"""Structured public error handling."""

from http import HTTPStatus
from typing import Any
from uuid import uuid4

from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from aios_api.middleware.correlation import CORRELATION_HEADER
from aios_api.models import ErrorDetail, ErrorResponse


class ApplicationError(Exception):
    """Expected application failure safe to expose through a stable contract."""

    def __init__(
        self,
        *,
        code: str,
        message: str,
        status_code: int,
        details: Any | None = None,
    ) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.status_code = status_code
        self.details = details


def correlation_id_for(request: Request) -> str:
    """Get middleware state or create a safe fallback for early failures."""
    value = getattr(request.state, "correlation_id", None)
    return value if isinstance(value, str) else str(uuid4())


def error_response(
    request: Request,
    *,
    status_code: int,
    code: str,
    message: str,
    details: Any | None = None,
) -> JSONResponse:
    """Build one normalized error response."""
    correlation_id = correlation_id_for(request)
    content = ErrorResponse(
        error=ErrorDetail(
            code=code,
            message=message,
            correlation_id=correlation_id,
            details=details,
        )
    )
    return JSONResponse(
        status_code=status_code,
        content=jsonable_encoder(content),
        headers={CORRELATION_HEADER: correlation_id},
    )


def register_error_handlers(app: FastAPI) -> None:
    """Register all public error mappings."""

    @app.exception_handler(ApplicationError)
    async def application_error_handler(
        request: Request,
        exception: ApplicationError,
    ) -> JSONResponse:
        return error_response(
            request,
            status_code=exception.status_code,
            code=exception.code,
            message=exception.message,
            details=exception.details,
        )

    @app.exception_handler(RequestValidationError)
    async def validation_error_handler(
        request: Request,
        exception: RequestValidationError,
    ) -> JSONResponse:
        return error_response(
            request,
            status_code=HTTPStatus.UNPROCESSABLE_ENTITY,
            code="request.validation_failed",
            message="Request validation failed",
            details=jsonable_encoder(exception.errors()),
        )

    @app.exception_handler(StarletteHTTPException)
    async def http_error_handler(
        request: Request,
        exception: StarletteHTTPException,
    ) -> JSONResponse:
        detail: object = exception.detail
        if isinstance(detail, str):
            message = detail
        else:
            message = "HTTP error"
        return error_response(
            request,
            status_code=exception.status_code,
            code=f"http.{exception.status_code}",
            message=message,
        )

    @app.exception_handler(Exception)
    async def unexpected_error_handler(
        request: Request,
        _exception: Exception,
    ) -> JSONResponse:
        return error_response(
            request,
            status_code=HTTPStatus.INTERNAL_SERVER_ERROR,
            code="internal.unexpected_error",
            message="An unexpected error occurred",
        )
