"""Immutable conversation records returned by persistence adapters."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from uuid import UUID


class MessageRole(StrEnum):
    """Roles permitted in persisted V1 chat history."""

    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"


def normalize_title(title: str) -> str:
    """Trim and validate a conversation title."""
    normalized = title.strip()
    if not normalized:
        raise ValueError("conversation title cannot be empty")
    if len(normalized) > 200:
        raise ValueError("conversation title exceeds 200 characters")
    return normalized


def validate_content(content: str) -> None:
    """Validate confidential message content without returning it."""
    if not content.strip():
        raise ValueError("message content cannot be empty")
    if len(content) > 1_000_000:
        raise ValueError("message content exceeds 1000000 characters")


@dataclass(frozen=True, slots=True)
class ConversationRecord:
    """One persisted conversation summary."""

    id: UUID
    title: str
    created_at: datetime
    updated_at: datetime

    def __post_init__(self) -> None:
        object.__setattr__(self, "title", normalize_title(self.title))
        if self.created_at.tzinfo is None or self.updated_at.tzinfo is None:
            raise ValueError("conversation timestamps must be timezone-aware")


@dataclass(frozen=True, slots=True)
class MessageRecord:
    """One ordered persisted chat message."""

    id: UUID
    conversation_id: UUID
    position: int
    role: MessageRole
    content: str = field(repr=False)
    created_at: datetime

    def __post_init__(self) -> None:
        if self.position < 0:
            raise ValueError("message position cannot be negative")
        validate_content(self.content)
        if self.created_at.tzinfo is None:
            raise ValueError("message timestamp must be timezone-aware")
