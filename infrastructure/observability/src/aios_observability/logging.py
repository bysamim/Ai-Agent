"""Single-line JSON logging configuration and emission."""

import json
import logging
from datetime import UTC, datetime
from typing import Any

from aios_observability.context import get_correlation_id
from aios_observability.events import Event, Outcome, validate_name
from aios_observability.redaction import sanitize

_EVENT_ATTRIBUTE = "aios_event"
_MANAGED_HANDLER = "aios_json"


class JsonFormatter(logging.Formatter):
    """Serialize explicitly structured event records."""

    def __init__(self, service: str) -> None:
        super().__init__()
        self._service = validate_name(service, "service")

    def format(self, record: logging.LogRecord) -> str:
        """Return one deterministic JSON object."""
        event = getattr(record, _EVENT_ATTRIBUTE, None)
        if not isinstance(event, Event):
            event = Event(name="log.unstructured", message=record.getMessage())
        payload: dict[str, Any] = {
            "timestamp": datetime.fromtimestamp(record.created, tz=UTC).isoformat(),
            "level": record.levelname.lower(),
            "service": self._service,
            "event": event.name,
        }
        optional = {
            "message": sanitize(event.message) if event.message is not None else None,
            "correlation_id": event.correlation_id,
            "outcome": event.outcome,
            "duration_ms": (round(event.duration_ms, 3) if event.duration_ms is not None else None),
        }
        payload.update({key: value for key, value in optional.items() if value is not None})
        if event.details:
            payload["details"] = sanitize(event.details)
        return json.dumps(payload, ensure_ascii=False, separators=(",", ":"), sort_keys=True)


def configure_logging(*, service: str, level: str) -> None:
    """Install exactly one managed stderr handler on the root logger."""
    root_logger = logging.getLogger()
    for handler in tuple(root_logger.handlers):
        if handler.get_name() == _MANAGED_HANDLER:
            root_logger.removeHandler(handler)
            handler.close()
    handler = logging.StreamHandler()
    handler.set_name(_MANAGED_HANDLER)
    handler.setFormatter(JsonFormatter(service))
    root_logger.addHandler(handler)
    root_logger.setLevel(level)


def log_event(
    logger: logging.Logger,
    level: int,
    name: str,
    *,
    message: str | None = None,
    correlation_id: str | None = None,
    outcome: Outcome | None = None,
    duration_ms: float | None = None,
    details: dict[str, Any] | None = None,
) -> None:
    """Emit one validated structured event."""
    resolved_correlation_id = get_correlation_id() if correlation_id is None else correlation_id
    event = Event(
        name=name,
        message=message,
        correlation_id=resolved_correlation_id,
        outcome=outcome,
        duration_ms=duration_ms,
        details=details or {},
    )
    logger.log(level, name, extra={_EVENT_ATTRIBUTE: event})
