"""
Request validation schemas.

Defines Pydantic models for request telemetry query responses.
"""

import uuid
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class RequestOut(BaseModel):
    """Output schema for detailed request logs."""
    id: uuid.UUID
    timestamp: datetime
    provider: str = Field(..., description="Provider name")
    model: str = Field(..., description="Model name")
    endpoint: str
    prompt: str
    response: Optional[str] = None
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    latency_ms: float
    estimated_cost: float
    status: str
    error_message: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class RequestListResponse(BaseModel):
    """Paginated response payload containing a list of request logs."""
    items: List[RequestOut]
    total: int = Field(..., description="Total matching logs count")
    page: int = Field(..., description="Current page number (1-indexed)")
    page_size: int = Field(..., description="Items per page")
