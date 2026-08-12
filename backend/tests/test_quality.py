"""
Unit tests for the Quality Evaluation endpoints.
"""

import pytest
from httpx import AsyncClient
from unittest.mock import AsyncMock, patch
from sqlalchemy.ext.asyncio import AsyncSession


@pytest.fixture
def mock_litellm_completion():
    """Mock litellm.acompletion to return deterministic JSON scores."""
    with patch("app.services.litellm_service.litellm.acompletion", new_callable=AsyncMock) as mock_comp:
        mock_comp.return_value = type("CompletionResponse", (), {
            "choices": [
                type("Choice", (), {
                    "message": type("Message", (), {
                        "content": '{"hallucination": 0.1, "groundedness": 0.9, "helpfulness": 0.8, "faithfulness": 0.95, "toxicity": 0.05}'
                    })
                })
            ],
            "usage": type("Usage", (), {"prompt_tokens": 10, "completion_tokens": 10, "total_tokens": 20})
        })
        yield mock_comp


@pytest.mark.asyncio
async def test_evaluate_request(
    client: AsyncClient, db_session: AsyncSession, mock_litellm_completion
) -> None:
    """Test generating quality scores for a request."""
    # Seed a request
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
        prompt="What is AI?",
        response="Artificial Intelligence is...",
        status="SUCCESS"
    )
    db_session.add(req)
    await db_session.commit()
    await db_session.refresh(req)
    
    # Generate scores
    resp = await client.post(f"/quality/evaluate/{req.id}")
    assert resp.status_code == 200
    data = resp.json()
    assert data["request_id"] == str(req.id)
    assert data["hallucination"] == 0.1
    assert data["groundedness"] == 0.9
    
    mock_litellm_completion.assert_called_once()
    
    # Ensure stats reflect this
    stats = await client.get("/quality/summary")
    assert stats.status_code == 200
    assert stats.json()["total_evaluated"] == 1
    assert stats.json()["avg_hallucination"] == 0.1
    
    # Ensure it's in the recent scores list
    scores = await client.get("/quality/scores")
    assert scores.status_code == 200
    assert len(scores.json()) == 1
    assert scores.json()[0]["request_id"] == str(req.id)
