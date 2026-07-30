"""Tests for conversation SQLAlchemy schema metadata."""

from typing import cast

from sqlalchemy import String, Table

from aios_database.conversations.models import ConversationRow, MessageRow


def test_conversation_and_message_schema_constraints() -> None:
    conversation = cast(Table, ConversationRow.__table__)
    message = cast(Table, MessageRow.__table__)

    assert conversation.schema == "aios_system"
    assert message.schema == "aios_system"
    assert isinstance(conversation.c.title.type, String)
    assert isinstance(message.c.role.type, String)
    assert conversation.c.title.type.length == 200
    assert message.c.role.type.length == 16
    assert next(iter(message.c.conversation_id.foreign_keys)).ondelete == "CASCADE"

    conversation_constraints = {constraint.name for constraint in conversation.constraints}
    message_constraints = {constraint.name for constraint in message.constraints}
    assert "ck_conversations_title_length" in conversation_constraints
    assert "ck_messages_position_non_negative" in message_constraints
    assert "ck_messages_role_allowed" in message_constraints
    assert "ck_messages_content_length" in message_constraints
    assert "uq_messages_conversation_id" in message_constraints

    assert {index.name for index in conversation.indexes} == {"ix_conversations_updated_at_id"}
    assert {index.name for index in message.indexes} == {"ix_messages_conversation_id_position"}
