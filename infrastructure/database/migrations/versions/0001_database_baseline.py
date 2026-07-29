"""Establish the infrastructure schema.

Revision ID: 0001_database_baseline
Revises:
Create Date: 2026-07-30
"""

from collections.abc import Sequence

from alembic import op

revision: str = "0001_database_baseline"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Create the system schema and application usage grant."""
    op.execute("CREATE SCHEMA aios_system AUTHORIZATION aios_owner")
    op.execute("GRANT USAGE ON SCHEMA aios_system TO aios_app")


def downgrade() -> None:
    """Remove the empty system schema."""
    op.execute("DROP SCHEMA aios_system")
