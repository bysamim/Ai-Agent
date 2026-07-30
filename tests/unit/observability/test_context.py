"""Tests for async-safe correlation context."""

from aios_observability.context import bind_correlation_id, get_correlation_id


def test_correlation_binding_is_nested_and_reset() -> None:
    assert get_correlation_id() is None

    with bind_correlation_id("outer"):
        assert get_correlation_id() == "outer"
        with bind_correlation_id("inner"):
            assert get_correlation_id() == "inner"
        assert get_correlation_id() == "outer"

    assert get_correlation_id() is None
