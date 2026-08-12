"""
Quality Evaluation API Router.
"""

import uuid
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_db_session
from app.quality.quality_service import QualityService
from app.schemas.quality import QualityMetricsSummary, QualityScoreOut
from app.services.litellm_service import LiteLLMService, get_litellm_service

router = APIRouter(prefix="/quality", tags=["Quality"])


def _get_quality_service() -> QualityService:
    return QualityService()


@router.post(
    "/evaluate/{request_id}",
    response_model=QualityScoreOut,
    status_code=status.HTTP_200_OK,
)
async def evaluate_request(
    request_id: uuid.UUID,
    db: AsyncSession = Depends(get_db_session),
    quality: QualityService = Depends(_get_quality_service),
    litellm: LiteLLMService = Depends(get_litellm_service),
):
    """Run an LLM-as-a-judge evaluation on a logged request."""
    try:
        return await quality.evaluate_request(db, litellm, request_id)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Evaluation failed: {str(e)}"
        )


@router.get(
    "/summary",
    response_model=QualityMetricsSummary,
    status_code=status.HTTP_200_OK,
)
async def get_summary(
    db: AsyncSession = Depends(get_db_session),
    quality: QualityService = Depends(_get_quality_service),
):
    """Get aggregated quality metrics across all evaluated requests."""
    return await quality.get_summary(db)


@router.get(
    "/scores",
    response_model=List[QualityScoreOut],
    status_code=status.HTTP_200_OK,
)
async def get_recent_evaluations(
    limit: int = 50,
    db: AsyncSession = Depends(get_db_session),
    quality: QualityService = Depends(_get_quality_service),
):
    """Fetch recent quality evaluations."""
    return await quality.get_recent_evaluations(db, limit)
