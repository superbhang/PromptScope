"""
Analytics endpoint tests.

Seeds request telemetry into the in-memory test database and verifies that
each analytics endpoint returns the correct response structure and values.
"""

import uuid
from datetime import datetime, timezone, timedelta
from decimal import Decimal

import pytest
import pytest_asyncio
from httpx import AsyncClient

from app.models.provider import Provider
from app.models.llm_model import LLMModel
from app.models.request import Request


# ── Helpers ───────────────────────────────────────────────────────────────


async def _seed_requests(db_session) -> None:
    """Insert a deterministic set of telemetry rows for analytics testing.

    Reuses the providers and models already seeded by ``conftest.py``
    (via ``seed_database``):

    * OpenAI  → gpt-4.1-mini
    * Gemini  → gemini-1.5-flash

    Creates 5 requests — 3 × OpenAI (1 error), 2 × Gemini (both success).
    """
    from sqlalchemy import select

    # Look up seeded providers
    openai = (
        await db_session.execute(select(Provider).where(Provider.name == "OpenAI"))
    ).scalar_one()
    gemini = (
        await db_session.execute(select(Provider).where(Provider.name == "Gemini"))
    ).scalar_one()

    # Look up seeded models
    gpt = (
        await db_session.execute(
            select(LLMModel).where(
                LLMModel.model_name == "gpt-4.1-mini",
                LLMModel.provider_id == openai.id,
            )
        )
    ).scalar_one()
    gem = (
        await db_session.execute(
            select(LLMModel).where(
                LLMModel.model_name == "gemini-1.5-flash",
                LLMModel.provider_id == gemini.id,
            )
        )
    ).scalar_one()

    base_time = datetime(2025, 7, 1, 12, 0, 0, tzinfo=timezone.utc)

    requests_data = [
        # OpenAI successes
        Request(
            timestamp=base_time,
            provider_id=openai.id,
            model_id=gpt.id,
            endpoint="/api/summarise",
            prompt="Summarise this document.",
            response="Here is a summary.",
            prompt_tokens=100,
            completion_tokens=50,
            total_tokens=150,
            latency_ms=1200.0,
            estimated_cost=Decimal("0.012"),
            status="SUCCESS",
        ),
        Request(
            timestamp=base_time + timedelta(days=1),
            provider_id=openai.id,
            model_id=gpt.id,
            endpoint="/api/translate",
            prompt="Translate to French.",
            response="Voici la traduction.",
            prompt_tokens=80,
            completion_tokens=60,
            total_tokens=140,
            latency_ms=900.0,
            estimated_cost=Decimal("0.008"),
            status="SUCCESS",
        ),
        # OpenAI error
        Request(
            timestamp=base_time + timedelta(days=2),
            provider_id=openai.id,
            model_id=gpt.id,
            endpoint="/api/summarise",
            prompt="Summarise another document.",
            response=None,
            prompt_tokens=0,
            completion_tokens=0,
            total_tokens=0,
            latency_ms=200.0,
            estimated_cost=Decimal("0.0"),
            status="ERROR",
            error_message="Rate limit exceeded",
        ),
        # Gemini successes
        Request(
            timestamp=base_time + timedelta(days=1),
            provider_id=gemini.id,
            model_id=gem.id,
            endpoint="/api/summarise",
            prompt="Summarise this report.",
            response="Report summary.",
            prompt_tokens=120,
            completion_tokens=40,
            total_tokens=160,
            latency_ms=700.0,
            estimated_cost=Decimal("0.005"),
            status="SUCCESS",
        ),
        Request(
            timestamp=base_time + timedelta(days=3),
            provider_id=gemini.id,
            model_id=gem.id,
            endpoint="/api/classify",
            prompt="Classify this text.",
            response="Category: tech.",
            prompt_tokens=60,
            completion_tokens=10,
            total_tokens=70,
            latency_ms=350.0,
            estimated_cost=Decimal("0.002"),
            status="SUCCESS",
        ),
    ]

    db_session.add_all(requests_data)
    await db_session.flush()


# ── Overview endpoint ─────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_overview_returns_200(client: AsyncClient, db_session) -> None:
    """GET /analytics/overview returns 200 with all expected fields."""
    await _seed_requests(db_session)
    resp = await client.get("/analytics/overview")
    assert resp.status_code == 200
    data = resp.json()

    assert data["total_requests"] == 5
    assert data["total_cost"] > 0
    assert data["avg_latency_ms"] > 0
    assert data["avg_tokens"] > 0
    assert 0 <= data["success_rate"] <= 100
    assert 0 <= data["error_rate"] <= 100
    assert isinstance(data["requests_over_time"], list)


@pytest.mark.asyncio
async def test_overview_success_error_rates(client: AsyncClient, db_session) -> None:
    """Success/error rates should match seeded data (4 success, 1 error)."""
    await _seed_requests(db_session)
    data = (await client.get("/analytics/overview")).json()

    assert data["success_rate"] == 80.0
    assert data["error_rate"] == 20.0


@pytest.mark.asyncio
async def test_overview_empty_db(client: AsyncClient) -> None:
    """Empty database should return zeroed metrics, not crash."""
    resp = await client.get("/analytics/overview")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total_requests"] == 0
    assert data["total_cost"] == 0
    assert data["success_rate"] == 0
    assert data["error_rate"] == 0


# ── Cost endpoint ─────────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_cost_returns_200(client: AsyncClient, db_session) -> None:
    """GET /analytics/cost returns 200 with breakdown lists."""
    await _seed_requests(db_session)
    resp = await client.get("/analytics/cost")
    assert resp.status_code == 200
    data = resp.json()

    assert data["total_cost"] > 0
    assert isinstance(data["daily_costs"], list)
    assert len(data["daily_costs"]) > 0
    assert isinstance(data["cost_by_provider"], list)
    assert len(data["cost_by_provider"]) == 2  # OpenAI + Gemini
    assert isinstance(data["cost_by_model"], list)
    assert isinstance(data["cost_by_endpoint"], list)
    assert isinstance(data["most_expensive"], list)
    assert len(data["most_expensive"]) <= 10


@pytest.mark.asyncio
async def test_cost_most_expensive_ordering(client: AsyncClient, db_session) -> None:
    """Most expensive list should be ordered descending by cost."""
    await _seed_requests(db_session)
    data = (await client.get("/analytics/cost")).json()
    costs = [r["estimated_cost"] for r in data["most_expensive"]]
    assert costs == sorted(costs, reverse=True)


@pytest.mark.asyncio
async def test_cost_empty_db(client: AsyncClient) -> None:
    """Empty database should return zero cost and empty lists."""
    resp = await client.get("/analytics/cost")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total_cost"] == 0
    assert data["daily_costs"] == []
    assert data["most_expensive"] == []


# ── Providers endpoint ────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_providers_returns_200(client: AsyncClient, db_session) -> None:
    """GET /analytics/providers returns 200 with provider stats."""
    await _seed_requests(db_session)
    resp = await client.get("/analytics/providers")
    assert resp.status_code == 200
    data = resp.json()

    assert isinstance(data["providers"], list)
    assert len(data["providers"]) == 2
    assert isinstance(data["latency_over_time"], list)
    assert isinstance(data["token_usage"], list)

    # Verify provider names are present
    names = {p["provider"] for p in data["providers"]}
    assert "OpenAI" in names
    assert "Gemini" in names


@pytest.mark.asyncio
async def test_providers_request_counts(client: AsyncClient, db_session) -> None:
    """Provider request counts should match seeded data."""
    await _seed_requests(db_session)
    data = (await client.get("/analytics/providers")).json()

    provider_map = {p["provider"]: p for p in data["providers"]}
    assert provider_map["OpenAI"]["request_count"] == 3
    assert provider_map["Gemini"]["request_count"] == 2


@pytest.mark.asyncio
async def test_providers_success_rates(client: AsyncClient, db_session) -> None:
    """OpenAI success rate should be ~66.67%, Gemini should be 100%."""
    await _seed_requests(db_session)
    data = (await client.get("/analytics/providers")).json()

    provider_map = {p["provider"]: p for p in data["providers"]}
    assert provider_map["OpenAI"]["success_rate"] == pytest.approx(66.67, abs=0.01)
    assert provider_map["Gemini"]["success_rate"] == 100.0


@pytest.mark.asyncio
async def test_providers_empty_db(client: AsyncClient) -> None:
    """Empty database should return empty provider lists."""
    resp = await client.get("/analytics/providers")
    assert resp.status_code == 200
    data = resp.json()
    assert data["providers"] == []
    assert data["latency_over_time"] == []
    assert data["token_usage"] == []


# ── Date filtering ────────────────────────────────────────────────────────


@pytest.mark.asyncio
async def test_overview_date_filter(client: AsyncClient, db_session) -> None:
    """Date filtering should narrow results to the specified range."""
    await _seed_requests(db_session)

    # Only requests on 2025-07-01 (1 request)
    resp = await client.get(
        "/analytics/overview",
        params={
            "date_start": "2025-07-01T00:00:00Z",
            "date_end": "2025-07-01T23:59:59Z",
        },
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["total_requests"] == 1
    assert data["success_rate"] == 100.0
