"""
Alembic environment configuration.

This file is executed by Alembic whenever a migration command is run
(``alembic revision``, ``alembic upgrade``, etc.).

Key decisions:

* **Sync driver** — Alembic's migration runner is synchronous, so we use
  the ``DATABASE_URL_SYNC`` DSN (``psycopg2``) rather than the async one.
* **target_metadata** — set to ``Base.metadata`` so that ``--autogenerate``
  can diff the ORM models against the live schema.

Import every model module here so that ``Base.metadata`` is fully populated
before autogenerate runs.
"""

import sys
from logging.config import fileConfig
from pathlib import Path

from alembic import context
from sqlalchemy import engine_from_config, pool

# ---------------------------------------------------------------------------
# Ensure the ``backend/`` directory is on sys.path so that ``app.*`` imports
# resolve correctly when Alembic is invoked from the ``backend/`` directory.
# ---------------------------------------------------------------------------
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.config import get_settings  # noqa: E402
from app.models.base import Base  # noqa: E402

# Import all models to register them on Base.metadata
import app.models  # noqa: F401,E402


# Alembic Config object
config = context.config

# Logging from alembic.ini
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Target metadata for autogenerate
target_metadata = Base.metadata

# Override the URL with the sync DSN from application settings
settings = get_settings()
config.set_main_option("sqlalchemy.url", settings.database_url_sync)


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode.

    Generates SQL scripts without connecting to the database.
    """
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode.

    Creates an engine, connects, and applies migrations inside a
    transaction.
    """
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
