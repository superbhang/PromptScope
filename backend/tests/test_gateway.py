"""
Unit and integration tests for the LLM Gateway API router.
"""

import pytest
from httpx import AsyncClient

pytestmark = pytest.mark.asyncio


async def test_chat_gateway_success(client: AsyncClient):
    """Verify POST /chat successfully routes a prompt, logs telemetry, and returns structured data."""
    payload = {
        "model": "gpt-4o",
        "messages": [
            {"role": "user", "content": "How far is the Moon?"}
        ],
        "temperature": 0.5,
        "max_tokens": 100,
        "endpoint": "frontend-user-chat"
    }

    response = await client.post("/chat", json=payload)
    assert response.status_code == 200

    data = response.json()
    assert "id" in data
    assert data["model"] == "gpt-4o"
    assert data["provider"] == "OpenAI"
    assert "mock response" in data["content"]

    # Check token usage mappings
    usage = data["usage"]
    assert usage["prompt_tokens"] == 15
    assert usage["completion_tokens"] == 20
    assert usage["total_tokens"] == 35

    assert data["latency_ms"] > 0
    # Cost math: (15 prompt * $2.50/M) + (20 completion * $10.00/M)
    # = (37.5 + 200) / 1,000,000 = 0.0002375 USD
    assert data["estimated_cost"] == pytest.approx(0.0002375)


async def test_chat_gateway_validation_errors(client: AsyncClient):
    """Verify POST /chat returns a 422 Unprocessable Entity when required fields are missing."""
    # Missing required messages field
    payload = {
        "model": "gpt-4o",
    }

    response = await client.post("/chat", json=payload)
    assert response.status_code == 422
