"""
Unit tests for the health check API endpoint.
"""

import pytest
from httpx import AsyncClient

pytestmark = pytest.mark.asyncio


async def test_health_check_endpoint(client: AsyncClient):
    """Verify GET /health returns 200 and matches the expected schema."""
    response = await client.get("/health")
    assert response.status_code == 200

    data = response.json()
    assert data["status"] == "healthy"
    assert "version" in data
    assert "environment" in data
    assert data["database"] == "connected"
    assert "timestamp" in data
