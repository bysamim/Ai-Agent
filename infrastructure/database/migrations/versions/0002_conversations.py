"""Add V1 conversations and ordered messages.

Revision ID: 0002_conversations
Revises: 0001_database_baseline
Create Date: 2026-07-30
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0002_conversations"
down_revision: str | None = "0001_database_baseline"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Create conversation history tables and application grants."""
    op.create_table(
        "conversations",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "char_length(btrim(title)) BETWEEN 1 AND 200",
            name=op.f("ck_conversations_title_length"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_conversations")),
        schema="aios_system",
    )
    op.create_index(
        "ix_conversations_updated_at_id",
        "conversations",
        ["updated_at", "id"],
        unique=False,
        schema="aios_system",
    )
    op.create_table(
        "messages",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("conversation_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("position", sa.Integer(), nullable=False),
        sa.Column("role", sa.String(length=16), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "char_length(btrim(content)) BETWEEN 1 AND 1000000",
            name=op.f("ck_messages_content_length"),
        ),
        sa.CheckConstraint(
            "position >= 0",
            name=op.f("ck_messages_position_non_negative"),
        ),
        sa.CheckConstraint(
            "role IN ('system', 'user', 'assistant')",
            name=op.f("ck_messages_role_allowed"),
        ),
        sa.ForeignKeyConstraint(
            ["conversation_id"],
            ["aios_system.conversations.id"],
            name=op.f("fk_messages_conversation_id_conversations"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_messages")),
        sa.UniqueConstraint(
            "conversation_id",
            "position",
            name=op.f("uq_messages_conversation_id"),
        ),
        schema="aios_system",
    )
    op.create_index(
        "ix_messages_conversation_id_position",
        "messages",
        ["conversation_id", "position"],
        unique=False,
        schema="aios_system",
    )
    op.execute(
        "GRANT SELECT, INSERT, UPDATE, DELETE ON "
        "aios_system.conversations, aios_system.messages TO aios_app"
    )


def downgrade() -> None:
    """Remove V1 conversation history tables."""
    op.drop_index(
        "ix_messages_conversation_id_position",
        table_name="messages",
        schema="aios_system",
    )
    op.drop_table("messages", schema="aios_system")
    op.drop_index(
        "ix_conversations_updated_at_id",
        table_name="conversations",
        schema="aios_system",
    )
    op.drop_table("conversations", schema="aios_system")
