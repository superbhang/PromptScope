"""
Unit tests for the Prompt Intelligence endpoints.
"""

import pytest
from httpx import AsyncClient
from unittest.mock import AsyncMock, patch
from sqlalchemy.ext.asyncio import AsyncSession


@pytest.fixture
def mock_litellm_embedding():
    """Mock litellm.aembedding to return deterministic vectors."""
    with patch("app.services.litellm_service.litellm.aembedding", new_callable=AsyncMock) as mock_emb:
        # Return a simple vector
        mock_emb.return_value = type("EmbeddingResponse", (), {
            "data": [{"embedding": [1.0, 0.0, 0.0]}]
        })
        yield mock_emb


@pytest.mark.asyncio
async def test_generate_embedding(
    client: AsyncClient, db_session: AsyncSession, mock_litellm_embedding
) -> None:
    """Test backfilling an embedding for a specific request."""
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
        prompt="Explain quantum physics",
        prompt_tokens=10,
        completion_tokens=10,
        total_tokens=20,
        status="SUCCESS"
    )
    db_session.add(req)
    await db_session.commit()
    await db_session.refresh(req)
    
    # Generate embedding
    resp = await client.post(f"/intelligence/embeddings/generate/{req.id}")
    assert resp.status_code == 200
    data = resp.json()
    assert data["request_id"] == str(req.id)
    assert data["embedding_model"] == "text-embedding-3-small"
    
    mock_litellm_embedding.assert_called_once()
    
    # Ensure stats reflect this
    stats = await client.get("/intelligence/stats")
    assert stats.json()["total_embeddings"] == 1


@pytest.mark.asyncio
async def test_analyze_prompt(
    client: AsyncClient, db_session: AsyncSession, mock_litellm_embedding
) -> None:
    """Test finding semantically similar prompts."""
    # Using the same mock means every prompt gets [1.0, 0.0, 0.0],
    # so cosine similarity will always be 1.0 (perfect match).
    
    # We rely on the first test's database state being rolled back by the fixture.
    # So we need to seed again if we want data, but let's just seed two requests.
    from app.models.request import Request
    from app.models.prompt_embedding import PromptEmbedding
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
    
    req1 = Request(
        timestamp=datetime.now(timezone.utc),
        provider_id=prov.id,
        model_id=mod.id,
        endpoint="/test",
        prompt="Tell me a joke",
        status="SUCCESS"
    )
    db_session.add(req1)
    await db_session.commit()
    await db_session.refresh(req1)
    
    emb1 = PromptEmbedding(
        request_id=req1.id,
        embedding_model="text-embedding-3-small",
        vector=[1.0, 0.0, 0.0]
    )
    db_session.add(emb1)
    await db_session.commit()
    
    # Analyze a new prompt
    payload = {"prompt": "Tell me a funny joke", "threshold": 0.9, "top_k": 5}
    resp = await client.post("/intelligence/analyze", json=payload)
    
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) == 1
    assert data[0]["request_id"] == str(req1.id)
    assert data[0]["similarity"] == 1.0
    assert data[0]["prompt"] == "Tell me a joke"
