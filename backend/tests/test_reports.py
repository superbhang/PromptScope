"""
Unit tests for the Reports endpoints.
"""

import pytest
from httpx import AsyncClient
from unittest.mock import AsyncMock, patch
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timezone, timedelta


@pytest.fixture
def mock_litellm_completion():
    """Mock litellm.acompletion to return a deterministic markdown summary."""
    with patch("app.services.litellm_service.litellm.acompletion", new_callable=AsyncMock) as mock_comp:
        mock_comp.return_value = type("CompletionResponse", (), {
            "choices": [
                type("Choice", (), {
                    "message": type("Message", (), {
                        "content": "This is a mock executive summary.\n- Cost: Good\n- Latency: Low"
                    })
                })
            ],
            "usage": type("Usage", (), {"prompt_tokens": 50, "completion_tokens": 20, "total_tokens": 70})
        })
        yield mock_comp


@pytest.mark.asyncio
async def test_generate_report(
    client: AsyncClient, db_session: AsyncSession, mock_litellm_completion
) -> None:
    """Test generating a daily report aggregates data correctly."""
    # Seed a request
    from app.models.request import Request
    from app.models.provider import Provider
    from app.models.llm_model import LLMModel
    
    prov = Provider(name="Test Prov", base_url="test")
    db_session.add(prov)
    await db_session.commit()
    await db_session.refresh(prov)
    
    mod = LLMModel(model_name="test-model", provider_id=prov.id)
    db_session.add(mod)
    await db_session.commit()
    await db_session.refresh(mod)
    
    now = datetime.now(timezone.utc)
    req = Request(
        timestamp=now,
        provider_id=prov.id,
        model_id=mod.id,
        endpoint="/test",
        prompt="Tell me a joke",
        prompt_tokens=10,
        completion_tokens=10,
        total_tokens=20,
        estimated_cost=0.005,
        latency_ms=100.0,
        status="SUCCESS"
    )
    db_session.add(req)
    await db_session.commit()
    
    # Generate report
    start_date = (now - timedelta(days=1)).isoformat()
    end_date = (now + timedelta(days=1)).isoformat()
    
    payload = {
        "report_type": "daily",
        "start_date": start_date,
        "end_date": end_date
    }
    
    resp = await client.post("/reports/generate", json=payload)
    assert resp.status_code == 201
    data = resp.json()
    assert data["report_type"] == "daily"
    assert "mock executive summary" in data["summary_text"]
    
    mock_litellm_completion.assert_called_once()
    
    # Verify report is listed
    list_resp = await client.get("/reports")
    assert list_resp.status_code == 200
    assert len(list_resp.json()) == 1
    assert list_resp.json()[0]["id"] == data["id"]
