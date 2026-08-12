"""
Unit and integration tests for Request Telemetry log query API routes.
"""

import pytest
from httpx import AsyncClient

pytestmark = pytest.mark.asyncio


async def test_requests_telemetry_workflow(client: AsyncClient):
    """Verify request telemetry is queried, paginated, and inspected by ID."""
    # 1. Initially request list should be empty
    response = await client.get("/requests")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 0
    assert len(data["items"]) == 0

    # 2. Trigger a successful gateway call to write a log
    payload = {
        "model": "gpt-4o",
        "messages": [{"role": "user", "content": "Query test"}],
        "endpoint": "billing-calc"
    }
    chat_resp = await client.post("/chat", json=payload)
    assert chat_resp.status_code == 200
    logged_id = chat_resp.json()["id"]

    # 3. Retrieve list and verify item exists
    list_resp = await client.get("/requests")
    assert list_resp.status_code == 200
    list_data = list_resp.json()
    assert list_data["total"] == 1


    assert len(list_data["items"]) == 1

    item = list_data["items"][0]
    assert item["id"] == logged_id
    assert item["provider"] == "OpenAI"
    assert item["model"] == "gpt-4o"
    assert item["endpoint"] == "billing-calc"
    assert item["status"] == "SUCCESS"
    assert "Query test" in item["prompt"]

    # 4. Filter by model name (success match)
    filter_resp1 = await client.get("/requests?model=gpt-4o")
    assert filter_resp1.json()["total"] == 1

    # Filter by model name (no match)
    filter_resp2 = await client.get("/requests?model=gemini-1.5-flash")
    assert filter_resp2.json()["total"] == 0

    # Filter by endpoint
    filter_resp3 = await client.get("/requests?endpoint=billing")
    assert filter_resp3.json()["total"] == 1

    # Filter by status
    filter_resp4 = await client.get("/requests?status=error")
    assert filter_resp4.json()["total"] == 0

    # 5. Retrieve detailed telemetry log by UUID
    detail_resp = await client.get(f"/requests/{logged_id}")
    assert detail_resp.status_code == 200
    detail_data = detail_resp.json()
    assert detail_data["id"] == logged_id
    assert detail_data["endpoint"] == "billing-calc"
    assert detail_data["prompt_tokens"] == 15

    # Test non-existent request ID
    fake_id = "00000000-0000-0000-0000-000000000000"
    missing_resp = await client.get(f"/requests/{fake_id}")
    assert missing_resp.status_code == 404
