"""
Pydantic schemas for the AI Advisor module.
"""

from datetime import datetime
import uuid
from pydantic import BaseModel, ConfigDict, Field


class RecommendationBase(BaseModel):
    """Base fields for a recommendation."""
    title: str = Field(..., description="Short title summarizing the recommendation.")
    description: str = Field(..., description="Detailed advice/explanation.")
    category: str = Field(..., description="Category (Cost, Latency, Quality, Prompt, Provider).")
    confidence: float = Field(..., description="Confidence score (0.0 to 1.0).")


class RecommendationCreate(RecommendationBase):
    """Schema for creating a recommendation (usually from LLM structured output)."""
    pass


class RecommendationOut(RecommendationBase):
    """Schema for returning a recommendation via the API."""
    id: uuid.UUID
    resolved: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class AdvisorAnalyzeResponse(BaseModel):
    """Response when a manual analysis is triggered."""
    message: str
    recommendations_generated: int
