"""Tests for immutable conversation persistence records."""

from datetime import UTC, datetime
from uuid import uuid4

import pytest

from aios_database.conversations.records import (
    ConversationRecord,
    MessageRecord,
    MessageRole,
    normalize_title,
    validate_content,
)

NOW = datetime(2026, 7, 30, tzinfo=UTC)


def test_title_is_trimmed_and_records_are_immutable() -> None:
    record = ConversationRecord(uuid4(), "  Project notes  ", NOW, NOW)

    assert record.title == "Project notes"
    with pytest.raises(AttributeError):
        record.title = "changed"  # type: ignore[misc]


@pytest.mark.parametrize("title", ["", "   ", "x" * 201])
def test_title_validation_rejects_invalid_values(title: str) -> None:
    with pytest.raises(ValueError, match="title"):
        normalize_title(title)


@pytest.mark.parametrize("content", ["", " \n ", "x" * 1_000_001])
def test_content_validation_rejects_invalid_values(content: str) -> None:
    with pytest.raises(ValueError, match="content"):
        validate_content(content)


def test_conversation_requires_timezone_aware_timestamps() -> None:
    naive = datetime(2026, 7, 30)
    with pytest.raises(ValueError, match="timezone-aware"):
        ConversationRecord(uuid4(), "Title", naive, NOW)
    with pytest.raises(ValueError, match="timezone-aware"):
        ConversationRecord(uuid4(), "Title", NOW, naive)


def test_message_validates_order_timestamp_and_hides_content() -> None:
    record = MessageRecord(
        uuid4(),
        uuid4(),
        0,
        MessageRole.USER,
        "private message",
        NOW,
    )
    assert "private message" not in repr(record)

    with pytest.raises(ValueError, match="position"):
        MessageRecord(uuid4(), uuid4(), -1, MessageRole.USER, "message", NOW)
    with pytest.raises(ValueError, match="timezone-aware"):
        MessageRecord(
            uuid4(),
            uuid4(),
            0,
            MessageRole.ASSISTANT,
            "message",
            datetime(2026, 7, 30),
        )
