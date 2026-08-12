"""
Async SQLAlchemy engine and session factory.

This module owns the database connection lifecycle.  The ``engine`` and
``async_session_factory`` are module-level singletons initialised lazily on
first access via ``init_engine()``.

Typical usage inside FastAPI lifespan::

    from app.database.session import init_engine, dispose_engine

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        init_engine()
        yield
        await dispose_engine()
"""

import logging
from typing import Optional

from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.config import get_settings

logger = logging.getLogger(__name__)

# Module-level singletons — initialised by ``init_engine()``.
engine: Optional[AsyncEngine] = None
async_session_factory: Optional[async_sessionmaker[AsyncSession]] = None


def init_engine() -> None:
    """Create the async engine and session factory from application settings.

    Safe to call multiple times; subsequent calls are no-ops.
    """
    global engine, async_session_factory

    if engine is not None:
        logger.debug("Engine already initialised — skipping.")
        return

    settings = get_settings()

    engine = create_async_engine(
        settings.database_url,
        echo=settings.environment == "development",
        pool_size=10,
        max_overflow=20,
        pool_pre_ping=True,
    )

    async_session_factory = async_sessionmaker(
        bind=engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )

    logger.info(
        "Database engine initialised (pool_size=10, max_overflow=20)",
    )


async def dispose_engine() -> None:
    """Gracefully close all pooled connections.

    Call this during application shutdown to avoid leaked connections.
    """
    global engine, async_session_factory

    if engine is not None:
        await engine.dispose()
        logger.info("Database engine disposed.")
        engine = None
        async_session_factory = None
