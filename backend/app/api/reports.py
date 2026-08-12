"""
Reports API Router.
"""

from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_db_session
from app.reports.report_service import ReportService
from app.schemas.report import ReportGenerateRequest, ReportOut
from app.services.litellm_service import LiteLLMService, get_litellm_service

router = APIRouter(prefix="/reports", tags=["Reports"])


def _get_report_service() -> ReportService:
    return ReportService()


@router.post(
    "/generate",
    response_model=ReportOut,
    status_code=status.HTTP_201_CREATED,
)
async def generate_report(
    payload: ReportGenerateRequest,
    db: AsyncSession = Depends(get_db_session),
    reports: ReportService = Depends(_get_report_service),
    litellm: LiteLLMService = Depends(get_litellm_service),
):
    """Generate a new AI-summarized executive report."""
    try:
        return await reports.generate_report(db, litellm, payload)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Report generation failed: {str(e)}"
        )


@router.get(
    "",
    response_model=List[ReportOut],
    status_code=status.HTTP_200_OK,
)
async def list_reports(
    limit: int = 50,
    db: AsyncSession = Depends(get_db_session),
    reports: ReportService = Depends(_get_report_service),
):
    """List historical reports."""
    return await reports.list_reports(db, limit)
