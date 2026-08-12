"""
Prompt Intelligence API Router.
"""

from typing import List
import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_db_session
from app.intelligence.intelligence_service import IntelligenceService
from app.schemas.intelligence import AnalyzeRequest, EmbeddingOut, SimilarPromptOut, IntelligenceStatsOut
from app.services.litellm_service import LiteLLMService, get_litellm_service

router = APIRouter(prefix="/intelligence", tags=["Intelligence"])


def _get_intelligence_service() -> IntelligenceService:
    return IntelligenceService()


@router.post(
    "/embeddings/generate/{request_id}",
    response_model=EmbeddingOut,
    status_code=status.HTTP_200_OK,
)
async def generate_embedding(
    request_id: uuid.UUID,
    db: AsyncSession = Depends(get_db_session),
    intelligence: IntelligenceService = Depends(_get_intelligence_service),
    litellm: LiteLLMService = Depends(get_litellm_service),
):
    """Generate and store an embedding for a specific historical request."""
    try:
        emb = await intelligence.generate_embedding(db, litellm, request_id)
        return EmbeddingOut.model_validate(emb)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate embedding: {str(e)}"
        )


@router.post(
    "/analyze",
    response_model=List[SimilarPromptOut],
    status_code=status.HTTP_200_OK,
)
async def analyze_prompt(
    payload: AnalyzeRequest,
    db: AsyncSession = Depends(get_db_session),
    intelligence: IntelligenceService = Depends(_get_intelligence_service),
    litellm: LiteLLMService = Depends(get_litellm_service),
):
    """Find historical requests semantically similar to the provided prompt."""
    try:
        return await intelligence.find_similar(
            db, litellm, payload.prompt, payload.threshold, payload.top_k
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to analyze prompt: {str(e)}"
        )


@router.get(
    "/stats",
    response_model=IntelligenceStatsOut,
    status_code=status.HTTP_200_OK,
)
async def get_stats(
    db: AsyncSession = Depends(get_db_session),
    intelligence: IntelligenceService = Depends(_get_intelligence_service),
):
    """Get high level stats for prompt intelligence."""
    total = await intelligence.get_total_embeddings(db)
    return IntelligenceStatsOut(total_embeddings=total)
