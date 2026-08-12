"""
Prompt Intelligence service.

Handles semantic embedding generation and similarity search.
"""

import logging
import math
import uuid
from typing import List

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.models.prompt_embedding import PromptEmbedding
from app.models.request import Request
from app.schemas.intelligence import SimilarPromptOut
from app.services.litellm_service import LiteLLMService

logger = logging.getLogger(__name__)


def cosine_similarity(v1: list[float], v2: list[float]) -> float:
    """Compute cosine similarity between two vectors."""
    dot = sum(a * b for a, b in zip(v1, v2))
    mag1 = math.sqrt(sum(a * a for a in v1))
    mag2 = math.sqrt(sum(b * b for b in v2))
    if mag1 == 0 or mag2 == 0:
        return 0.0
    return dot / (mag1 * mag2)


class IntelligenceService:
    """Service for prompt embeddings and semantic search."""

    async def generate_embedding(
        self, session: AsyncSession, litellm_service: LiteLLMService, request_id: uuid.UUID
    ) -> PromptEmbedding:
        """Generate and save an embedding for a specific logged request."""
        # 1. Fetch the request
        stmt = select(Request).where(Request.id == request_id)
        result = await session.execute(stmt)
        req = result.scalar_one_or_none()
        
        if not req:
            raise ValueError(f"Request {request_id} not found")
            
        if not req.prompt:
            raise ValueError(f"Request {request_id} has no prompt text to embed")

        # 2. Check if embedding already exists
        stmt_check = select(PromptEmbedding).where(PromptEmbedding.request_id == request_id)
        existing = (await session.execute(stmt_check)).scalar_one_or_none()
        if existing:
            return existing

        # 3. Call LiteLLM to get embedding
        model = "text-embedding-3-small"
        try:
            vector = await litellm_service.embedding(input_text=req.prompt, model=model)
        except Exception as e:
            logger.error("Failed to generate embedding for request %s: %s", request_id, e)
            raise

        # 4. Save to DB
        embedding_record = PromptEmbedding(
            request_id=request_id,
            embedding_model=model,
            vector=vector
        )
        session.add(embedding_record)
        await session.commit()
        await session.refresh(embedding_record)
        
        logger.info("Generated embedding for request %s", request_id)
        return embedding_record

    async def find_similar(
        self, session: AsyncSession, litellm_service: LiteLLMService, text: str, threshold: float = 0.85, top_k: int = 5
    ) -> List[SimilarPromptOut]:
        """Find historical requests with semantically similar prompts.
        
        Generates an embedding for the input text, loads all embeddings from the database,
        and computes cosine similarity in-memory.
        """
        if not text.strip():
            return []

        # 1. Embed the input text
        try:
            query_vector = await litellm_service.embedding(input_text=text)
        except Exception as e:
            logger.error("Failed to generate embedding for query: %s", e)
            raise

        # 2. Fetch all embeddings and their associated requests
        stmt = select(PromptEmbedding).options(joinedload(PromptEmbedding.request))
        result = await session.execute(stmt)
        all_embeddings = result.scalars().all()

        matches = []
        for emb in all_embeddings:
            sim = cosine_similarity(query_vector, emb.vector)
            if sim >= threshold:
                matches.append((sim, emb))

        # 3. Sort by similarity (descending) and take top_k
        matches.sort(key=lambda x: x[0], reverse=True)
        top_matches = matches[:top_k]

        return [
            SimilarPromptOut(
                request_id=emb.request_id,
                prompt=emb.request.prompt,
                similarity=sim,
                timestamp=emb.request.timestamp,
                endpoint=emb.request.endpoint
            )
            for sim, emb in top_matches
        ]

    async def get_total_embeddings(self, session: AsyncSession) -> int:
        """Count how many requests have been embedded."""
        stmt = select(func.count(PromptEmbedding.request_id))
        result = await session.execute(stmt)
        return result.scalar_one() or 0
