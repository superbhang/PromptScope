"""
Analytics response schemas.

Pydantic models for the three analytics API endpoints:

* ``GET /analytics/overview``  → :class:`OverviewResponse`
* ``GET /analytics/cost``      → :class:`CostResponse`
* ``GET /analytics/providers`` → :class:`ProviderResponse`
"""

import uuid
from datetime import datetime
from typing import List

from pydantic import BaseModel, Field


# ── Shared building blocks ────────────────────────────────────────────────


class TimeSeriesPoint(BaseModel):
    """A single data point in a time-series chart."""

    date: str = Field(..., description="ISO-8601 date string (YYYY-MM-DD)")
    value: float = Field(..., description="Metric value for this date")


class CostBreakdown(BaseModel):
    """Cost attributed to a single category (provider / model / endpoint)."""

    label: str = Field(..., description="Category label")
    cost: float = Field(..., description="Aggregated cost in USD")


class ExpensiveRequest(BaseModel):
    """Abbreviated telemetry for a high-cost request."""

    id: uuid.UUID
    timestamp: datetime
    provider: str
    model: str
    endpoint: str
    estimated_cost: float
    total_tokens: int


# ── Overview ──────────────────────────────────────────────────────────────


class OverviewResponse(BaseModel):
    """High-level KPI snapshot of the platform.

    Used by dashboard cards and the requests-over-time chart.
    """

    total_requests: int = Field(..., description="Total number of logged requests")
    total_cost: float = Field(..., description="Sum of estimated costs (USD)")
    avg_latency_ms: float = Field(
        ..., description="Average round-trip latency in milliseconds"
    )
    avg_tokens: float = Field(
        ..., description="Average total tokens per request"
    )
    success_rate: float = Field(
        ..., description="Percentage of requests with SUCCESS status"
    )
    error_rate: float = Field(
        ..., description="Percentage of requests with ERROR status"
    )
    requests_over_time: List[TimeSeriesPoint] = Field(
        default_factory=list,
        description="Daily request counts for the selected period",
    )


# ── Cost ──────────────────────────────────────────────────────────────────


class CostResponse(BaseModel):
    """Detailed cost analytics with multiple breakdown dimensions."""

    total_cost: float = Field(..., description="Aggregate cost for the period (USD)")
    daily_costs: List[TimeSeriesPoint] = Field(
        default_factory=list,
        description="Daily cost series",
    )
    cost_by_provider: List[CostBreakdown] = Field(
        default_factory=list,
        description="Cost grouped by LLM provider",
    )
    cost_by_model: List[CostBreakdown] = Field(
        default_factory=list,
        description="Cost grouped by model",
    )
    cost_by_endpoint: List[CostBreakdown] = Field(
        default_factory=list,
        description="Cost grouped by calling endpoint",
    )
    most_expensive: List[ExpensiveRequest] = Field(
        default_factory=list,
        description="Top 10 most expensive individual requests",
    )


# ── Providers ─────────────────────────────────────────────────────────────


class ProviderStats(BaseModel):
    """Aggregated statistics for a single LLM provider."""

    provider: str
    request_count: int
    total_cost: float
    avg_latency_ms: float
    avg_tokens: float
    success_rate: float


class ProviderLatencyPoint(BaseModel):
    """Daily average latency for a specific provider."""

    date: str = Field(..., description="ISO-8601 date string")
    provider: str
    avg_latency_ms: float


class ProviderTokenUsage(BaseModel):
    """Prompt-vs-completion token split for a provider."""

    provider: str
    prompt_tokens: int
    completion_tokens: int


class ProviderResponse(BaseModel):
    """Per-provider comparison analytics."""

    providers: List[ProviderStats] = Field(
        default_factory=list,
        description="Aggregate stats per provider",
    )
    latency_over_time: List[ProviderLatencyPoint] = Field(
        default_factory=list,
        description="Daily average latency per provider",
    )
    token_usage: List[ProviderTokenUsage] = Field(
        default_factory=list,
        description="Token usage split per provider",
    )
