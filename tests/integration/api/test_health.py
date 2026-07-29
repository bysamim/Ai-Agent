"""HTTP integration tests for health and error contracts."""

import asyncio
from collections.abc import Mapping
from http import HTTPStatus
from typing import Any
from uuid import UUID, uuid4

import pytest
from fastapi import FastAPI, HTTPException, Query
from httpx import ASGITransport, AsyncClient, Response

from aios_api.application.health import ReadinessResult
from aios_api.config import ApiSettings
from aios_api.errors import ApplicationError
from aios_api.main import create_app
from aios_api.middleware.correlation import CORRELATION_HEADER, get_correlation_id


class UnavailableDatabase:
    """Safe fake for a required database check."""

    @property
    def name(self) -> str:
        return "database"

    async def check(self) -> ReadinessResult:
        return ReadinessResult(name=self.name, ready=False, message="unavailable")


def get(
    application: FastAPI,
    path: str,
    *,
    headers: Mapping[str, str] | None = None,
    params: Mapping[str, Any] | None = None,
    raise_app_exceptions: bool = True,
) -> Response:
    """Send one request directly to the ASGI application."""

    async def send() -> Response:
        transport = ASGITransport(
            app=application,
            raise_app_exceptions=raise_app_exceptions,
        )
        async with AsyncClient(
            transport=transport,
            base_url="http://testserver",
        ) as client:
            return await client.get(path, headers=headers, params=params)

    return asyncio.run(send())


def test_liveness_is_cheap_and_correlated() -> None:
    supplied = str(uuid4())
    application = create_app(settings=ApiSettings(environment="test"))

    response = get(
        application,
        "/api/v1/health/live",
        headers={CORRELATION_HEADER: supplied},
    )

    assert response.status_code == HTTPStatus.OK
    assert response.headers[CORRELATION_HEADER] == supplied
    assert response.json() == {
        "status": "ok",
        "service": "aios-api",
        "version": "0.1.0",
        "checks": [],
    }
    assert get_correlation_id() is None


def test_invalid_correlation_id_is_replaced() -> None:
    application = create_app(settings=ApiSettings(environment="test"))

    response = get(
        application,
        "/api/v1/health/live",
        headers={CORRELATION_HEADER: "invalid\rvalue"},
    )

    generated = response.headers[CORRELATION_HEADER]
    assert str(UUID(generated)) == generated


def test_readiness_succeeds_without_dependencies() -> None:
    application = create_app(settings=ApiSettings(environment="test"))

    response = get(application, "/api/v1/health/ready")

    assert response.status_code == HTTPStatus.OK
    assert response.json()["status"] == "ready"
    assert response.json()["checks"] == []


def test_readiness_reports_unavailable_dependency() -> None:
    application = create_app(
        settings=ApiSettings(environment="test"),
        readiness_checks=(UnavailableDatabase(),),
    )

    response = get(application, "/api/v1/health/ready")

    assert response.status_code == HTTPStatus.SERVICE_UNAVAILABLE
    assert response.json()["status"] == "not_ready"
    assert response.json()["checks"] == [
        {
            "name": "database",
            "status": "not_ready",
            "message": "unavailable",
        }
    ]


def test_not_found_uses_structured_error_envelope() -> None:
    application = create_app(settings=ApiSettings(environment="test"))

    response = get(application, "/missing")

    assert response.status_code == HTTPStatus.NOT_FOUND
    assert response.json()["error"]["code"] == "http.404"
    assert response.json()["error"]["message"] == "Not Found"
    assert response.json()["error"]["correlation_id"] == response.headers[CORRELATION_HEADER]


@pytest.mark.parametrize(
    ("status_code", "expected_message"),
    [(HTTPStatus.BAD_REQUEST, "HTTP error"), (499, "HTTP error")],
)
def test_structured_http_detail_is_not_exposed(
    status_code: int,
    expected_message: str,
) -> None:
    application = create_app(settings=ApiSettings(environment="test"))

    @application.get("/test-http-error")
    async def http_error_endpoint() -> None:
        raise HTTPException(status_code=status_code, detail={"private": "detail"})

    response = get(application, "/test-http-error")

    assert response.status_code == status_code
    assert response.json()["error"]["code"] == f"http.{status_code}"
    assert response.json()["error"]["message"] == expected_message
    assert "private" not in response.text


def test_validation_error_uses_structured_error_envelope() -> None:
    application = create_app(settings=ApiSettings(environment="test"))

    @application.get("/test-validation")
    async def validation_endpoint(value: int = Query()) -> dict[str, int]:
        return {"value": value}

    response = get(application, "/test-validation", params={"value": "wrong"})

    assert response.status_code == HTTPStatus.UNPROCESSABLE_ENTITY
    assert response.json()["error"]["code"] == "request.validation_failed"
    assert response.json()["error"]["details"][0]["loc"] == ["query", "value"]


def test_application_error_uses_declared_public_details() -> None:
    application = create_app(settings=ApiSettings(environment="test"))

    @application.get("/test-application-error")
    async def failing_endpoint() -> None:
        raise ApplicationError(
            code="example.conflict",
            message="Example conflict",
            status_code=HTTPStatus.CONFLICT,
            details={"field": "example"},
        )

    response = get(application, "/test-application-error")

    assert response.status_code == HTTPStatus.CONFLICT
    assert response.json()["error"]["code"] == "example.conflict"
    assert response.json()["error"]["details"] == {"field": "example"}


def test_unexpected_error_hides_internal_detail() -> None:
    application = create_app(settings=ApiSettings(environment="test"))

    @application.get("/test-unexpected-error")
    async def unexpected_endpoint() -> None:
        raise RuntimeError("private failure")

    response = get(
        application,
        "/test-unexpected-error",
        raise_app_exceptions=False,
    )

    assert response.status_code == HTTPStatus.INTERNAL_SERVER_ERROR
    assert response.json()["error"]["code"] == "internal.unexpected_error"
    assert "private failure" not in response.text
    assert response.headers[CORRELATION_HEADER] == response.json()["error"]["correlation_id"]
