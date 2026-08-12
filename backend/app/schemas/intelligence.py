"""
Pydantic schemas for the Prompt Intelligence module.
"""

from typing import List, Optional
from pydantic import BaseModel, ConfigDict
import uuid
from datetime import datetime


class EmbeddingOut(BaseModel):
    """Schema representing a stored prompt embedding."""
    request_id: uuid.UUID
    embedding_model: str
    
    model_config = ConfigDict(from_attributes=True)


class SimilarPromptOut(BaseModel):
    """Schema representing a similar historical prompt."""
    request_id: uuid.UUID
    prompt: str
    similarity: float
    timestamp: datetime
    endpoint: str


class AnalyzeRequest(BaseModel):
    """Request payload for finding similar prompts by text."""
    prompt: str
    threshold: float = 0.85
    top_k: int = 5


class IntelligenceStatsOut(BaseModel):
    """Basic stats for intelligence dashboard."""
    total_embeddings: int
