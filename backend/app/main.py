"""
LLM Observatory — FastAPI Application Entry Point.

Creates the FastAPI application with:

* Structured logging initialisation.
* Async database engine lifecycle (startup / shutdown).
* LiteLLM service initialisation.
* CORS middleware.
* API router registration.

Run with::

    uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
"""

import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.health import router as health_router
from app.api.gateway import router as gateway_router
from app.api.requests import router as requests_router
from app.api.analytics import router as analytics_router
from app.api.advisor import router as advisor_router
from app.api.intelligence import router as intelligence_router
from app.api.quality import router as quality_router
from app.api.reports import router as reports_router
from app.config import get_settings
from app.database.session import dispose_engine, init_engine, async_session_factory
from app.database.seed import seed_database
from app.logging_config import setup_logging
from app.services.litellm_service import init_litellm_service


logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Manage application startup and shutdown lifecycle.

    Startup:
        1. Initialise structured logging.
        2. Create the async database engine and session factory.
        3. Initialise the LiteLLM service singleton.

    Shutdown:
        1. Dispose the database engine and release pooled connections.
    """
    settings = get_settings()

    # ── Startup ──────────────────────────────────────────────────────────
    setup_logging(log_level=settings.log_level)
    logger.info(
        "Starting %s v%s (%s)",
        settings.app_name,
        settings.app_version,
        settings.environment,
    )

    init_engine()
    init_litellm_service(settings=settings)

    # Create tables automatically if they do not exist
    from app.database import session as db_session
    from app.models import Base
    if db_session.engine:
        async with db_session.engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    # Seed initial database providers and models
    if db_session.async_session_factory:
        async with db_session.async_session_factory() as session:
            try:
                await seed_database(session)
            except Exception as exc:
                logger.error("Failed to seed database at startup: %s", exc)

    logger.info("Application startup complete.")

    yield

    # ── Shutdown ─────────────────────────────────────────────────────────
    logger.info("Shutting down…")
    await dispose_engine()
    logger.info("Shutdown complete.")


def create_app() -> FastAPI:
    """Application factory.

    Returns a fully configured ``FastAPI`` instance with middleware and
    routers attached.
    """
    settings = get_settings()

    application = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description=(
            "AI Operations Intelligence Platform — monitor, analyse, "
            "and optimise your LLM applications."
        ),
        lifespan=lifespan,
    )

    # ── Middleware ────────────────────────────────────────────────────────
    application.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Tighten in production
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # ── Routers ──────────────────────────────────────────────────────────
    application.include_router(health_router)
    application.include_router(gateway_router)
    application.include_router(requests_router)
    application.include_router(analytics_router)
    application.include_router(advisor_router)
    application.include_router(intelligence_router)
    application.include_router(quality_router)
    application.include_router(reports_router)

    return application


# Module-level app instance used by ``uvicorn app.main:app``
app = create_app()
