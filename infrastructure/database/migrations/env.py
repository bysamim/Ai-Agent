"""Alembic environment for the AI-OS PostgreSQL schema."""

from logging.config import fileConfig

from alembic import context
from sqlalchemy import create_engine, pool, text

from aios_database.config import DatabaseSettings
from aios_database.metadata import metadata

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = metadata


def run_migrations_offline() -> None:
    """Reject offline migrations because role assumption requires PostgreSQL."""
    raise RuntimeError("offline migrations are not supported")


def run_migrations_online() -> None:
    """Run transactional migrations as the non-login object owner."""
    settings = DatabaseSettings()
    connectable = create_engine(
        settings.url(),
        poolclass=pool.NullPool,
        connect_args={
            "connect_timeout": settings.connect_timeout_seconds,
            "options": f"-c statement_timeout={settings.statement_timeout_ms}",
        },
    )

    try:
        with connectable.begin() as connection:
            connection.execute(text("SET ROLE aios_owner"))
            context.configure(
                connection=connection,
                target_metadata=target_metadata,
                compare_type=True,
                render_as_batch=False,
                transaction_per_migration=True,
            )
            with context.begin_transaction():
                context.run_migrations()
    finally:
        connectable.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
