"""
Analytics Engine service.

Performs SQL aggregation queries against the ``requests`` table (joined
with ``providers`` and ``models`` where necessary) to produce the data
consumed by the three analytics endpoints.

All methods accept an optional date range and return plain Pydantic models
so the API layer can serialise them directly.
"""

import logging
from datetime import datetime
from decimal import Decimal
from typing import Optional

from sqlalchemy import case, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.models.llm_model import LLMModel
from app.models.provider import Provider
from app.models.request import Request
from app.schemas.analytics import (
    CostBreakdown,
    CostResponse,
    ExpensiveRequest,
    OverviewResponse,
    ProviderLatencyPoint,
    ProviderResponse,
    ProviderStats,
    ProviderTokenUsage,
    TimeSeriesPoint,
)

logger = logging.getLogger(__name__)


class AnalyticsService:
    """Stateless service for telemetry aggregation queries."""

    # ── helpers ────────────────────────────────────────────────────────────

    @staticmethod
    def _apply_date_filters(
        query,
        date_start: Optional[datetime] = None,
        date_end: Optional[datetime] = None,
    ):
        """Append optional timestamp range filters to *query*."""
        if date_start:
            query = query.where(Request.timestamp >= date_start)
        if date_end:
            query = query.where(Request.timestamp <= date_end)
        return query

    # ── Overview ───────────────────────────────────────────────────────────

    async def get_overview(
        self,
        session: AsyncSession,
        date_start: Optional[datetime] = None,
        date_end: Optional[datetime] = None,
    ) -> OverviewResponse:
        """Return high-level KPIs and a daily request-count series.

        Parameters
        ----------
        session:
            Active async database session.
        date_start / date_end:
            Optional time-range boundaries (inclusive).
        """
        # ── Scalar aggregates ─────────────────────────────────────────────
        agg_query = select(
            func.count(Request.id).label("total_requests"),
            func.coalesce(func.sum(Request.estimated_cost), 0).label("total_cost"),
            func.coalesce(func.avg(Request.latency_ms), 0).label("avg_latency"),
            func.coalesce(func.avg(Request.total_tokens), 0).label("avg_tokens"),
            func.coalesce(
                func.sum(case((Request.status == "SUCCESS", 1), else_=0)), 0
            ).label("success_count"),
            func.coalesce(
                func.sum(case((Request.status == "ERROR", 1), else_=0)), 0
            ).label("error_count"),
        )
        agg_query = self._apply_date_filters(agg_query, date_start, date_end)

        result = await session.execute(agg_query)
        row = result.one()

        total = row.total_requests or 0
        success_rate = (row.success_count / total * 100) if total else 0.0
        error_rate = (row.error_count / total * 100) if total else 0.0

        # ── Daily request counts ──────────────────────────────────────────
        date_col = func.date(Request.timestamp)
        daily_query = (
            select(
                date_col.label("date"),
                func.count(Request.id).label("count"),
            )
            .group_by(date_col)
            .order_by(date_col)
        )
        daily_query = self._apply_date_filters(daily_query, date_start, date_end)

        daily_result = await session.execute(daily_query)
        requests_over_time = [
            TimeSeriesPoint(date=str(r.date), value=float(r.count))
            for r in daily_result.all()
        ]

        return OverviewResponse(
            total_requests=total,
            total_cost=float(row.total_cost),
            avg_latency_ms=round(float(row.avg_latency), 2),
            avg_tokens=round(float(row.avg_tokens), 2),
            success_rate=round(success_rate, 2),
            error_rate=round(error_rate, 2),
            requests_over_time=requests_over_time,
        )

    # ── Cost ───────────────────────────────────────────────────────────────

    async def get_cost_analytics(
        self,
        session: AsyncSession,
        date_start: Optional[datetime] = None,
        date_end: Optional[datetime] = None,
    ) -> CostResponse:
        """Return cost breakdowns across multiple dimensions.

        Parameters
        ----------
        session:
            Active async database session.
        date_start / date_end:
            Optional time-range boundaries (inclusive).
        """
        # ── Total cost ────────────────────────────────────────────────────
        total_q = select(
            func.coalesce(func.sum(Request.estimated_cost), 0).label("total")
        )
        total_q = self._apply_date_filters(total_q, date_start, date_end)
        total_cost = float((await session.execute(total_q)).scalar_one())

        # ── Daily cost series ─────────────────────────────────────────────
        date_col = func.date(Request.timestamp)
        daily_q = (
            select(
                date_col.label("date"),
                func.sum(Request.estimated_cost).label("cost"),
            )
            .group_by(date_col)
            .order_by(date_col)
        )
        daily_q = self._apply_date_filters(daily_q, date_start, date_end)
        daily_costs = [
            TimeSeriesPoint(date=str(r.date), value=float(r.cost))
            for r in (await session.execute(daily_q)).all()
        ]

        # ── Cost by provider ──────────────────────────────────────────────
        prov_q = (
            select(
                Provider.name.label("provider"),
                func.sum(Request.estimated_cost).label("cost"),
            )
            .join(Provider, Request.provider_id == Provider.id)
            .group_by(Provider.name)
            .order_by(func.sum(Request.estimated_cost).desc())
        )
        prov_q = self._apply_date_filters(prov_q, date_start, date_end)
        cost_by_provider = [
            CostBreakdown(label=r.provider, cost=float(r.cost))
            for r in (await session.execute(prov_q)).all()
        ]

        # ── Cost by model ─────────────────────────────────────────────────
        model_q = (
            select(
                LLMModel.model_name.label("model"),
                func.sum(Request.estimated_cost).label("cost"),
            )
            .join(LLMModel, Request.model_id == LLMModel.id)
            .group_by(LLMModel.model_name)
            .order_by(func.sum(Request.estimated_cost).desc())
        )
        model_q = self._apply_date_filters(model_q, date_start, date_end)
        cost_by_model = [
            CostBreakdown(label=r.model, cost=float(r.cost))
            for r in (await session.execute(model_q)).all()
        ]

        # ── Cost by endpoint ─────────────────────────────────────────────
        ep_q = (
            select(
                Request.endpoint.label("endpoint"),
                func.sum(Request.estimated_cost).label("cost"),
            )
            .group_by(Request.endpoint)
            .order_by(func.sum(Request.estimated_cost).desc())
        )
        ep_q = self._apply_date_filters(ep_q, date_start, date_end)
        cost_by_endpoint = [
            CostBreakdown(label=r.endpoint, cost=float(r.cost))
            for r in (await session.execute(ep_q)).all()
        ]

        # ── Most expensive requests (top 10) ─────────────────────────────
        top_q = (
            select(Request)
            .join(Provider, Request.provider_id == Provider.id)
            .join(LLMModel, Request.model_id == LLMModel.id)
            .options(joinedload(Request.provider), joinedload(Request.model))
            .order_by(Request.estimated_cost.desc())
            .limit(10)
        )
        top_q = self._apply_date_filters(top_q, date_start, date_end)
        top_result = await session.execute(top_q)
        most_expensive = [
            ExpensiveRequest(
                id=r.id,
                timestamp=r.timestamp,
                provider=r.provider.name,
                model=r.model.model_name,
                endpoint=r.endpoint,
                estimated_cost=float(r.estimated_cost),
                total_tokens=r.total_tokens,
            )
            for r in top_result.scalars().unique().all()
        ]

        return CostResponse(
            total_cost=total_cost,
            daily_costs=daily_costs,
            cost_by_provider=cost_by_provider,
            cost_by_model=cost_by_model,
            cost_by_endpoint=cost_by_endpoint,
            most_expensive=most_expensive,
        )

    # ── Providers ──────────────────────────────────────────────────────────

    async def get_provider_analytics(
        self,
        session: AsyncSession,
        date_start: Optional[datetime] = None,
        date_end: Optional[datetime] = None,
    ) -> ProviderResponse:
        """Return per-provider comparison statistics.

        Parameters
        ----------
        session:
            Active async database session.
        date_start / date_end:
            Optional time-range boundaries (inclusive).
        """
        # ── Per-provider aggregate stats ──────────────────────────────────
        stats_q = (
            select(
                Provider.name.label("provider"),
                func.count(Request.id).label("request_count"),
                func.coalesce(func.sum(Request.estimated_cost), 0).label("total_cost"),
                func.coalesce(func.avg(Request.latency_ms), 0).label("avg_latency"),
                func.coalesce(func.avg(Request.total_tokens), 0).label("avg_tokens"),
                func.coalesce(
                    func.sum(case((Request.status == "SUCCESS", 1), else_=0)), 0
                ).label("success_count"),
            )
            .join(Provider, Request.provider_id == Provider.id)
            .group_by(Provider.name)
            .order_by(func.count(Request.id).desc())
        )
        stats_q = self._apply_date_filters(stats_q, date_start, date_end)

        stats_rows = (await session.execute(stats_q)).all()
        providers = []
        for r in stats_rows:
            total = r.request_count or 0
            success_rate = (r.success_count / total * 100) if total else 0.0
            providers.append(
                ProviderStats(
                    provider=r.provider,
                    request_count=total,
                    total_cost=float(r.total_cost),
                    avg_latency_ms=round(float(r.avg_latency), 2),
                    avg_tokens=round(float(r.avg_tokens), 2),
                    success_rate=round(success_rate, 2),
                )
            )

        # ── Daily latency per provider ────────────────────────────────────
        date_col = func.date(Request.timestamp)
        lat_q = (
            select(
                date_col.label("date"),
                Provider.name.label("provider"),
                func.avg(Request.latency_ms).label("avg_latency"),
            )
            .join(Provider, Request.provider_id == Provider.id)
            .group_by(date_col, Provider.name)
            .order_by(date_col)
        )
        lat_q = self._apply_date_filters(lat_q, date_start, date_end)
        latency_over_time = [
            ProviderLatencyPoint(
                date=str(r.date),
                provider=r.provider,
                avg_latency_ms=round(float(r.avg_latency), 2),
            )
            for r in (await session.execute(lat_q)).all()
        ]

        # ── Token usage per provider ──────────────────────────────────────
        tok_q = (
            select(
                Provider.name.label("provider"),
                func.coalesce(func.sum(Request.prompt_tokens), 0).label(
                    "prompt_tokens"
                ),
                func.coalesce(func.sum(Request.completion_tokens), 0).label(
                    "completion_tokens"
                ),
            )
            .join(Provider, Request.provider_id == Provider.id)
            .group_by(Provider.name)
            .order_by(Provider.name)
        )
        tok_q = self._apply_date_filters(tok_q, date_start, date_end)
        token_usage = [
            ProviderTokenUsage(
                provider=r.provider,
                prompt_tokens=int(r.prompt_tokens),
                completion_tokens=int(r.completion_tokens),
            )
            for r in (await session.execute(tok_q)).all()
        ]

        return ProviderResponse(
            providers=providers,
            latency_over_time=latency_over_time,
            token_usage=token_usage,
        )
