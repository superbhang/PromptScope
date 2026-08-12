"""
FastAPI dependency-injection providers.

Each function in this module is designed to be used with ``Depends()`` in
route signatures.  They yield or return shared resources (database sessions,
service singletons, settings) so that route handlers stay thin and testable.
"""

import logging
from typing import AsyncGenerator

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import Settings, get_settings
from app.database import session as db_session
from app.services.litellm_service import LiteLLMService, get_litellm_service


logger = logging.getLogger(__name__)


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """Yield an async database session for the duration of a request."""
    if db_session.async_session_factory is None:
        db_session.init_engine()

    if db_session.async_session_factory is None:
        raise RuntimeError(
            "Database engine not initialised. "
            "Ensure init_engine() is called during app startup."
        )

    async with db_session.async_session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


def get_settings_dep() -> Settings:
    """Return the cached application settings.

    This is a thin wrapper so that routes declare ``Depends(get_settings_dep)``
    and can be tested by overriding the dependency.
    """
    return get_settings()


def get_litellm_service_dep() -> LiteLLMService:
    """Return the LiteLLMService singleton.

    Wrapped as a dependency so it can be overridden in tests.
    """
    return get_litellm_service()


def get_gateway_service_dep(
    settings: Settings = Depends(get_settings_dep),
    litellm_service: LiteLLMService = Depends(get_litellm_service_dep),
) -> "GatewayService":
    """Return the GatewayService instance, injected with settings and LiteLLM service."""
    from app.services.gateway_service import GatewayService
    return GatewayService(settings=settings, litellm_service=litellm_service)

