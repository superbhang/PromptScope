"""
Unit tests for the AI Advisor endpoints.
"""

import json
import pytest
from httpx import AsyncClient
from unittest.mock import AsyncMock, patch
from sqlalchemy.ext.asyncio import AsyncSession
from litellm import ModelResponse

from app.models.recommendation import Recommendation


@pytest.fixture
def mock_litellm_completion():
    """Mock the litellm completion to return a deterministic JSON response."""
    with patch("app.advisor.advisor_service.LiteLLMService.completion", new_callable=AsyncMock) as mock_comp:
        mock_response = ModelResponse()
        mock_response.choices = [
            type("Choice", (), {
                "message": type("Message", (), {
                    "content": json.dumps([
                        {
                            "title": "Switch to GPT-4o-mini",
                            "description": "Consider switching simple tasks to a cheaper model.",
                            "category": "Cost",
                            "confidence": 0.95
                        },
                        {
                            "title": "Cache Prompts",
                            "description": "High duplicate prompt ratio detected.",
                            "category": "Latency",
                            "confidence": 0.85
                        }
                    ])
                })
            })
        ]
        mock_comp.return_value = mock_response
        yield mock_comp


@pytest.mark.asyncio
async def test_analyze_telemetry_creates_recommendations(
    client: AsyncClient, db_session: AsyncSession, mock_litellm_completion
) -> None:
    """Triggering analysis should call LLM and save recommendations."""
    # Seed a request so the advisor has something to analyze
    from app.models.request import Request
    from app.models.provider import Provider
    from app.models.llm_model import LLMModel
    from datetime import datetime, timezone
    
    prov = Provider(name="Test Prov", base_url="test")
    db_session.add(prov)
    await db_session.commit()
    await db_session.refresh(prov)
    
    mod = LLMModel(model_name="test-model", provider_id=prov.id)
    db_session.add(mod)
    await db_session.commit()
    await db_session.refresh(mod)
    
    req = Request(
        timestamp=datetime.now(timezone.utc),
        provider_id=prov.id,
        model_id=mod.id,
        endpoint="/test",
        prompt="test",
        prompt_tokens=10,
        completion_tokens=10,
        total_tokens=20,
        status="SUCCESS"
    )
    db_session.add(req)
    await db_session.commit()

    # First ensure DB is empty of recommendations
    resp = await client.get("/advisor/recommendations")
    assert resp.status_code == 200
    assert len(resp.json()) == 0

    # Trigger analysis
    analyze_resp = await client.post("/advisor/analyze")
    assert analyze_resp.status_code == 200
    data = analyze_resp.json()
    assert data["message"] == "Analysis complete."
    assert data["recommendations_generated"] == 2
    
    mock_litellm_completion.assert_called_once()

    # Verify recommendations are now in the DB
    resp2 = await client.get("/advisor/recommendations")
    assert resp2.status_code == 200
    recs = resp2.json()
    assert len(recs) == 2
    
    titles = [r["title"] for r in recs]
    assert "Switch to GPT-4o-mini" in titles
    assert "Cache Prompts" in titles
    
    assert recs[0]["resolved"] is False


@pytest.mark.asyncio
async def test_resolve_recommendation(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    """Resolving a recommendation updates its status and filters it from the active list."""
    rec = Recommendation(
        title="To be resolved",
        description="Fix this",
        category="Quality",
        confidence=0.5
    )
    db_session.add(rec)
    await db_session.commit()
    await db_session.refresh(rec)
    rec_id = str(rec.id)

    patch_resp = await client.patch(f"/advisor/recommendations/{rec_id}/resolve")
    assert patch_resp.status_code == 200
    assert patch_resp.json()["resolved"] is True

    get_resp = await client.get("/advisor/recommendations")
    assert len(get_resp.json()) == 0

    get_all_resp = await client.get("/advisor/recommendations?include_resolved=true")
    assert len(get_all_resp.json()) == 1
    assert get_all_resp.json()[0]["id"] == rec_id


@pytest.mark.asyncio
async def test_resolve_invalid_recommendation(client: AsyncClient) -> None:
    """Attempting to resolve a non-existent recommendation returns 404."""
    import uuid
    fake_id = str(uuid.uuid4())
    resp = await client.patch(f"/advisor/recommendations/{fake_id}/resolve")
    assert resp.status_code == 404
