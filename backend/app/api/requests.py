"""
Request Telemetry API endpoints.

Provides routes to list and retrieve logged LLM request telemetry from the database.
Supports pagination, sorting, and filtering by provider, model, status, and endpoint.
"""

import logging
import uuid
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select, func
from sqlalchemy.orm import joinedload

from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_db_session
from app.models.request import Request
from app.models.provider import Provider
from app.models.llm_model import LLMModel
from app.schemas.request import RequestListResponse, RequestOut

logger = logging.getLogger(__name__)

router = APIRouter(tags=["Requests"])


@router.get(
    "/requests",
    response_model=RequestListResponse,
    status_code=status.HTTP_200_OK,
    summary="Get logged request telemetry logs",
)
async def list_requests(
    page: int = Query(1, ge=1, description="Page number (1-indexed)"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    provider: Optional[str] = Query(None, description="Filter by provider name"),
    model: Optional[str] = Query(None, description="Filter by model name"),
    status_filter: Optional[str] = Query(None, alias="status", description="Filter by status (SUCCESS/ERROR)"),
    endpoint: Optional[str] = Query(None, description="Filter by calling endpoint"),
    date_start: Optional[datetime] = Query(None, description="Filter logs starting from date"),
    date_end: Optional[datetime] = Query(None, description="Filter logs ending on date"),
    db: AsyncSession = Depends(get_db_session),
) -> RequestListResponse:
    """Retrieve a paginated list of logged request telemetry matching filters."""
    # Build query with eager loading to prevent lazy-loading errors in async context
    query = select(Request).join(Request.provider).join(Request.model).options(
        joinedload(Request.provider),
        joinedload(Request.model)
    )

    # Apply filters
    if provider:
        query = query.where(Provider.name.ilike(f"%{provider}%"))
    if model:
        query = query.where(LLMModel.model_name.ilike(f"%{model}%"))
    if status_filter:
        query = query.where(Request.status == status_filter.upper())
    if endpoint:
        query = query.where(Request.endpoint.ilike(f"%{endpoint}%"))
    if date_start:
        query = query.where(Request.timestamp >= date_start)
    if date_end:
        query = query.where(Request.timestamp <= date_end)

    # Get total count (for pagination metadata)
    count_query = select(func.count()).select_from(query.subquery())
    total_count_result = await db.execute(count_query)
    total_count = total_count_result.scalar_one()

    # Apply pagination and ordering
    offset = (page - 1) * page_size
    query = query.order_by(Request.timestamp.desc()).offset(offset).limit(page_size)

    result = await db.execute(query)
    requests = result.scalars().all()

    # Map to schema output
    items = []
    for r in requests:
        items.append(
            RequestOut(
                id=r.id,
                timestamp=r.timestamp,
                provider=r.provider.name,
                model=r.model.model_name,
                endpoint=r.endpoint,
                prompt=r.prompt,
                response=r.response,
                prompt_tokens=r.prompt_tokens,
                completion_tokens=r.completion_tokens,
                total_tokens=r.total_tokens,
                latency_ms=r.latency_ms,
                estimated_cost=float(r.estimated_cost),
                status=r.status,
                error_message=r.error_message,
                created_at=r.created_at,
            )
        )

    return RequestListResponse(
        items=items,
        total=total_count,
        page=page,
        page_size=page_size,
    )


@router.get(
    "/requests/{id}",
    response_model=RequestOut,
    status_code=status.HTTP_200_OK,
    summary="Get single request log by ID",
)
async def get_request(
    id: uuid.UUID,
    db: AsyncSession = Depends(get_db_session),
) -> RequestOut:
    """Retrieve detailed telemetry for a single logged request by UUID."""
    query = (
        select(Request)
        .join(Request.provider)
        .join(Request.model)
        .options(
            joinedload(Request.provider),
            joinedload(Request.model)
        )
        .where(Request.id == id)
    )
    result = await db.execute(query)
    r = result.scalar_one_or_none()

    if not r:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Request telemetry log not found with ID {id}",
        )

    return RequestOut(
        id=r.id,
        timestamp=r.timestamp,
        provider=r.provider.name,
        model=r.model.model_name,
        endpoint=r.endpoint,
        prompt=r.prompt,
        response=r.response,
        prompt_tokens=r.prompt_tokens,
        completion_tokens=r.completion_tokens,
        total_tokens=r.total_tokens,
        latency_ms=r.latency_ms,
        estimated_cost=float(r.estimated_cost),
        status=r.status,
        error_message=r.error_message,
        created_at=r.created_at,
    )
