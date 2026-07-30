"""Tests for deterministic JSON log emission."""

import json
import logging
from datetime import datetime, timedelta
from io import StringIO
from typing import Any

from aios_observability.context import bind_correlation_id
from aios_observability.events import Event
from aios_observability.logging import JsonFormatter, configure_logging, log_event
from aios_observability.redaction import REDACTED


def record_with(event: Event | None = None) -> logging.LogRecord:
    """Build one stable test log record."""
    record = logging.LogRecord(
        name="test",
        level=logging.INFO,
        pathname="private/path.py",
        lineno=1,
        msg="fallback message",
        args=(),
        exc_info=None,
    )
    record.created = 0
    if event is not None:
        record.aios_event = event
    return record


def test_json_formatter_emits_schema_redaction_and_utc_timestamp() -> None:
    formatter = JsonFormatter("aios-api")
    payload = json.loads(
        formatter.format(
            record_with(
                Event(
                    name="api.request.completed",
                    message="complete",
                    correlation_id="request-1",
                    outcome="success",
                    duration_ms=1.23456,
                    details={"status_code": 200, "authorization": "private"},
                )
            )
        )
    )

    assert datetime.fromisoformat(payload["timestamp"]).utcoffset() == timedelta(0)
    assert payload == {
        "timestamp": payload["timestamp"],
        "level": "info",
        "service": "aios-api",
        "event": "api.request.completed",
        "message": "complete",
        "correlation_id": "request-1",
        "outcome": "success",
        "duration_ms": 1.235,
        "details": {"status_code": 200, "authorization": REDACTED},
    }
    assert "pathname" not in payload


def test_json_formatter_contains_unstructured_standard_records() -> None:
    payload = json.loads(JsonFormatter("aios-api").format(record_with()))

    assert payload["event"] == "log.unstructured"
    assert payload["message"] == "fallback message"


def test_configure_logging_replaces_only_managed_handler_and_emits_context() -> None:
    root_logger = logging.getLogger()
    original_handlers = tuple(root_logger.handlers)
    original_level = root_logger.level
    stream = StringIO()
    observer = logging.StreamHandler(stream)
    root_logger.addHandler(observer)
    try:
        configure_logging(service="aios-worker", level="INFO")
        configure_logging(service="aios-worker", level="INFO")
        managed = [handler for handler in root_logger.handlers if handler.get_name() == "aios_json"]

        with bind_correlation_id("worker-1"):
            log_event(
                logging.getLogger("test.observability"),
                logging.INFO,
                "worker.ready",
                details={"state": "ready"},
            )

        assert len(managed) == 1
        assert "worker.ready" in stream.getvalue()
    finally:
        for handler in tuple(root_logger.handlers):
            if handler not in original_handlers:
                root_logger.removeHandler(handler)
                handler.close()
        root_logger.setLevel(original_level)


def test_event_omits_empty_optional_fields() -> None:
    payload: dict[str, Any] = json.loads(
        JsonFormatter("aios-api").format(record_with(Event(name="api.starting")))
    )

    assert set(payload) == {"timestamp", "level", "service", "event"}


def test_message_is_bounded() -> None:
    payload = json.loads(
        JsonFormatter("aios-api").format(record_with(Event(name="api.message", message="x" * 600)))
    )

    assert len(payload["message"]) < 600
    assert payload["message"].endswith("[TRUNCATED]")
