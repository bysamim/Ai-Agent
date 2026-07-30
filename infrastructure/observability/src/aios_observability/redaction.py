"""Bounded recursive sanitization for structured telemetry."""

from collections.abc import Mapping, Sequence
from enum import Enum
from math import isfinite
from typing import Any

REDACTED = "[REDACTED]"
TRUNCATED = "[TRUNCATED]"
_SENSITIVE_KEYS = {
    "accesstoken",
    "apikey",
    "authorization",
    "connectionurl",
    "cookie",
    "databaseurl",
    "documentbody",
    "documentcontent",
    "documenttext",
    "idtoken",
    "password",
    "prompt",
    "promptcontent",
    "refreshtoken",
    "secret",
    "token",
}
_MAX_DEPTH = 5
_MAX_ITEMS = 32
_MAX_STRING = 512
_MAX_KEY = 64


def _safe_key(key: object) -> str:
    if isinstance(key, str):
        return key[:_MAX_KEY]
    return type(key).__name__


def _is_sensitive_key(key: str) -> bool:
    normalized = "".join(character for character in key.lower() if character.isalnum())
    return (
        normalized in _SENSITIVE_KEYS
        or normalized.endswith("password")
        or normalized.endswith("secret")
        or normalized.endswith("credential")
        or normalized.endswith("token")
    )


def sanitize(value: Any, *, _depth: int = 0) -> Any:
    """Return a JSON-safe bounded copy without sensitive values."""
    if _depth >= _MAX_DEPTH:
        return TRUNCATED
    if value is None or isinstance(value, bool | int):
        return value
    if isinstance(value, float):
        return value if isfinite(value) else "<non-finite>"
    if isinstance(value, str):
        return value if len(value) <= _MAX_STRING else f"{value[:_MAX_STRING]}{TRUNCATED}"
    if isinstance(value, Enum):
        return sanitize(value.value, _depth=_depth + 1)
    if isinstance(value, Mapping):
        sanitized: dict[str, Any] = {}
        for index, (raw_key, item) in enumerate(value.items()):
            if index >= _MAX_ITEMS:
                sanitized[TRUNCATED] = TRUNCATED
                break
            key = _safe_key(raw_key)
            sanitized[key] = (
                REDACTED if _is_sensitive_key(key) else sanitize(item, _depth=_depth + 1)
            )
        return sanitized
    if isinstance(value, Sequence) and not isinstance(value, bytes | bytearray):
        items = [sanitize(item, _depth=_depth + 1) for item in value[:_MAX_ITEMS]]
        if len(value) > _MAX_ITEMS:
            items.append(TRUNCATED)
        return items
    return f"<{type(value).__name__}>"
