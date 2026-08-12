"""
Analytics API endpoints.

Provides routes to query aggregated telemetry data:

* ``GET /analytics/overview``   — KPI cards and request trend
* ``GET /analytics/cost``       — Cost breakdowns and daily series
* ``GET /analytics/providers``  — Per-provider comparison statistics

All endpoints accept optional ``date_start`` and ``date_end`` query
parameters for time-range filtering.
"""

import logging
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.analytics.analytics_service import AnalyticsService
from app.dependencies import get_db_session
from app.schemas.analytics import CostResponse, OverviewResponse, ProviderResponse

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/analytics", tags=["Analytics"])


def _get_analytics_service() -> AnalyticsService:
    """Dependency provider for :class:`AnalyticsService`."""
    return AnalyticsService()


@router.get(
    "/overview",
    response_model=OverviewResponse,
    status_code=status.HTTP_200_OK,
    summary="Get platform overview KPIs",
)
async def analytics_overview(
    date_start: Optional[datetime] = Query(
        None, description="Filter from this date (inclusive)"
    ),
    date_end: Optional[datetime] = Query(
        None, description="Filter until this date (inclusive)"
    ),
    db: AsyncSession = Depends(get_db_session),
    service: AnalyticsService = Depends(_get_analytics_service),
) -> OverviewResponse:
    """Return high-level metrics: total requests, cost, latency, tokens,
    success/error rates, and a daily request-count time-series."""
    logger.info("Analytics overview requested (date_start=%s, date_end=%s)", date_start, date_end)
    return await service.get_overview(db, date_start=date_start, date_end=date_end)


@router.get(
    "/cost",
    response_model=CostResponse,
    status_code=status.HTTP_200_OK,
    summary="Get cost analytics",
)
async def analytics_cost(
    date_start: Optional[datetime] = Query(
        None, description="Filter from this date (inclusive)"
    ),
    date_end: Optional[datetime] = Query(
        None, description="Filter until this date (inclusive)"
    ),
    db: AsyncSession = Depends(get_db_session),
    service: AnalyticsService = Depends(_get_analytics_service),
) -> CostResponse:
    """Return cost breakdowns by provider, model, and endpoint, plus a
    daily cost series and the top-10 most expensive requests."""
    logger.info("Analytics cost requested (date_start=%s, date_end=%s)", date_start, date_end)
    return await service.get_cost_analytics(db, date_start=date_start, date_end=date_end)


@router.get(
    "/providers",
    response_model=ProviderResponse,
    status_code=status.HTTP_200_OK,
    summary="Get per-provider analytics",
)
async def analytics_providers(
    date_start: Optional[datetime] = Query(
        None, description="Filter from this date (inclusive)"
    ),
    date_end: Optional[datetime] = Query(
        None, description="Filter until this date (inclusive)"
    ),
    db: AsyncSession = Depends(get_db_session),
    service: AnalyticsService = Depends(_get_analytics_service),
) -> ProviderResponse:
    """Return per-provider stats, daily latency trends, and token usage
    breakdowns."""
    logger.info("Analytics providers requested (date_start=%s, date_end=%s)", date_start, date_end)
    return await service.get_provider_analytics(db, date_start=date_start, date_end=date_end)
