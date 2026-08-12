"""
Health check API endpoint.

Provides a ``GET /health`` route that returns application status and
confirms database connectivity by executing a lightweight query.
"""

import logging
from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import Settings
from app.dependencies import get_db_session, get_settings_dep

logger = logging.getLogger(__name__)

router = APIRouter(tags=["Health"])


@router.get("/health")
async def health_check(
    settings: Settings = Depends(get_settings_dep),
    db: AsyncSession = Depends(get_db_session),
) -> dict:
    """Return application health status.

    The response includes:

    * **status** — ``"healthy"`` when the database is reachable, otherwise
      ``"degraded"``.
    * **version** — application version from settings.
    * **environment** — current deployment environment.
    * **database** — ``"connected"`` or an error description.
    * **timestamp** — ISO-8601 UTC timestamp of the check.
    """
    db_status = "connected"

    try:
        await db.execute(text("SELECT 1"))
        logger.debug("Health check: database is reachable.")
    except Exception as exc:
        db_status = f"error: {exc}"
        logger.error("Health check: database unreachable — %s", exc)

    overall = "healthy" if db_status == "connected" else "degraded"

    return {
        "status": overall,
        "version": settings.app_version,
        "environment": settings.environment,
        "database": db_status,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
