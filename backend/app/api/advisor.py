"""
AI Advisor API Router.
"""

from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.advisor.advisor_service import AdvisorService
from app.dependencies import get_db_session
from app.schemas.advisor import AdvisorAnalyzeResponse, RecommendationOut
from app.services.litellm_service import LiteLLMService, get_litellm_service

router = APIRouter(prefix="/advisor", tags=["Advisor"])


def _get_advisor_service() -> AdvisorService:
    return AdvisorService()


@router.post(
    "/analyze",
    response_model=AdvisorAnalyzeResponse,
    status_code=status.HTTP_200_OK,
)
async def analyze_telemetry(
    db: AsyncSession = Depends(get_db_session),
    advisor: AdvisorService = Depends(_get_advisor_service),
    litellm: LiteLLMService = Depends(get_litellm_service),
):
    """Trigger the AI Advisor to analyze recent telemetry and generate recommendations."""
    try:
        count = await advisor.generate_recommendations(db, litellm)
        return AdvisorAnalyzeResponse(
            message="Analysis complete.", recommendations_generated=count
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate recommendations: {str(e)}"
        )


@router.get(
    "/recommendations",
    response_model=List[RecommendationOut],
    status_code=status.HTTP_200_OK,
)
async def list_recommendations(
    include_resolved: bool = False,
    db: AsyncSession = Depends(get_db_session),
    advisor: AdvisorService = Depends(_get_advisor_service),
):
    """Fetch active (or all) recommendations."""
    return await advisor.get_recommendations(db, include_resolved=include_resolved)


@router.patch(
    "/recommendations/{recommendation_id}/resolve",
    response_model=RecommendationOut,
    status_code=status.HTTP_200_OK,
)
async def resolve_recommendation(
    recommendation_id: str,
    db: AsyncSession = Depends(get_db_session),
    advisor: AdvisorService = Depends(_get_advisor_service),
):
    """Mark a recommendation as resolved."""
    try:
        return await advisor.resolve_recommendation(db, recommendation_id)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
