"""Tests for bounded structured-data redaction."""

from enum import Enum

from aios_observability.redaction import REDACTED, TRUNCATED, sanitize


class ExampleState(Enum):
    """Serializable enum fixture."""

    READY = "ready"


class PrivateObject:
    """Object whose representation must never be called."""

    def __repr__(self) -> str:
        raise AssertionError("repr must not be called")


def test_sanitize_redacts_nested_secret_classes_without_mutating_input() -> None:
    original = {
        "password": "private",
        "nested": {
            "access_token": "private",
            "document_content": "private",
            "prompt": "private",
            "token_count": 42,
            "document_id": "safe-id",
        },
    }

    result = sanitize(original)

    assert result == {
        "password": REDACTED,
        "nested": {
            "access_token": REDACTED,
            "document_content": REDACTED,
            "prompt": REDACTED,
            "token_count": 42,
            "document_id": "safe-id",
        },
    }
    assert original["password"] == "private"


def test_sanitize_bounds_strings_sequences_mappings_and_depth() -> None:
    result = sanitize(
        {
            "long": "x" * 600,
            "items": list(range(40)),
            "mapping": {str(index): index for index in range(40)},
            "deep": {"a": {"b": {"c": {"d": {"e": "hidden"}}}}},
        }
    )

    assert str(result["long"]).endswith(TRUNCATED)
    assert len(result["items"]) == 33
    assert result["items"][-1] == TRUNCATED
    assert result["mapping"][TRUNCATED] == TRUNCATED
    assert result["deep"]["a"]["b"]["c"]["d"] == TRUNCATED


def test_sanitize_handles_enum_non_string_keys_and_unsupported_objects() -> None:
    result = sanitize(
        {
            99: ExampleState.READY,
            "object": PrivateObject(),
            "bytes": b"secret",
            "tuple": (1, 2),
            "not_a_number": float("nan"),
        }
    )

    assert result == {
        "int": "ready",
        "object": "<PrivateObject>",
        "bytes": "<bytes>",
        "tuple": [1, 2],
        "not_a_number": "<non-finite>",
    }
