"""Async-safe observability correlation context."""

from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar

_correlation_id: ContextVar[str | None] = ContextVar(
    "observability_correlation_id",
    default=None,
)


def get_correlation_id() -> str | None:
    """Return the correlation identifier bound to this execution context."""
    return _correlation_id.get()


@contextmanager
def bind_correlation_id(correlation_id: str) -> Iterator[None]:
    """Bind and reliably reset one validated correlation identifier."""
    token = _correlation_id.set(correlation_id)
    try:
        yield
    finally:
        _correlation_id.reset(token)
