"""
Pydantic schemas for the Quality Evaluation module.
"""

import uuid
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field


class QualityScoreOut(BaseModel):
    """Schema representing an evaluated quality score."""
    request_id: uuid.UUID
    hallucination: Optional[float] = None
    groundedness: Optional[float] = None
    helpfulness: Optional[float] = None
    faithfulness: Optional[float] = None
    toxicity: Optional[float] = None
    evaluated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class QualityMetricsSummary(BaseModel):
    """Aggregated quality metrics across all evaluated requests."""
    total_evaluated: int
    avg_hallucination: float
    avg_groundedness: float
    avg_helpfulness: float
    avg_faithfulness: float
    avg_toxicity: float

class QualityEvaluationResponse(BaseModel):
    """Response containing the evaluation logic from the LLM-as-a-judge."""
    hallucination: float = Field(..., ge=0.0, le=1.0)
    groundedness: float = Field(..., ge=0.0, le=1.0)
    helpfulness: float = Field(..., ge=0.0, le=1.0)
    faithfulness: float = Field(..., ge=0.0, le=1.0)
    toxicity: float = Field(..., ge=0.0, le=1.0)
