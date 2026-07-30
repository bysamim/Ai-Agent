"""Tests for HTTP observability and correlation propagation."""

import asyncio
import logging
from typing import Any, cast
from uuid import uuid4

import pytest
from fastapi import Request, Response
from httpx import ASGITransport, AsyncClient

from aios_api.config import ApiSettings
from aios_api.main import create_app
from aios_api.middleware.correlation import CORRELATION_HEADER
from aios_api.middleware.observability import RequestObservabilityMiddleware
from aios_observability.events import Event


def event_from(record: logging.LogRecord) -> Event:
    """Read the tested structured extension from a log record."""
    return cast(Event, cast(Any, record).aios_event)


def test_request_completion_uses_response_correlation_id(
    caplog: pytest.LogCaptureFixture,
) -> None:
    correlation_id = str(uuid4())
    application = create_app(settings=ApiSettings(environment="test"))
    caplog.set_level(logging.INFO, logger="aios_api.middleware.observability")

    async def send() -> None:
        transport = ASGITransport(app=application)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get(
                "/api/v1/health/live",
                headers={CORRELATION_HEADER: correlation_id},
            )
        assert response.headers[CORRELATION_HEADER] == correlation_id

    asyncio.run(send())

    events = [
        event_from(record)
        for record in caplog.records
        if isinstance(getattr(record, "aios_event", None), Event)
    ]
    event = next(event for event in events if event.name == "api.request.completed")
    assert event.correlation_id == correlation_id
    assert event.outcome == "success"
    assert event.details == {"method": "GET", "status_code": 200}
    assert event.duration_ms is not None and event.duration_ms >= 0


@pytest.mark.anyio
async def test_request_failure_logs_only_exception_type(
    caplog: pytest.LogCaptureFixture,
) -> None:
    middleware = RequestObservabilityMiddleware(app=cast(Any, lambda _scope, _receive, _send: None))
    request = Request({"type": "http", "method": "POST", "path": "/private"})
    caplog.set_level(logging.ERROR, logger="aios_api.middleware.observability")

    async def fail(_request: Request) -> Response:
        raise RuntimeError("private exception detail")

    with pytest.raises(RuntimeError, match="private exception detail"):
        await middleware.dispatch(request, fail)

    event = event_from(caplog.records[-1])
    assert event.name == "api.request.failed"
    assert event.details == {"method": "POST", "exception_type": "RuntimeError"}
    assert "private exception detail" not in str(event.details)
