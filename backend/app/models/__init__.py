"""
LLM Observatory — ORM Models package.

Exposes all models so they are discovered by SQLAlchemy and Alembic.
"""

from app.models.base import Base
from app.models.provider import Provider
from app.models.llm_model import LLMModel
from app.models.request import Request
from app.models.quality_score import QualityScore
from app.models.recommendation import Recommendation
from app.models.prompt_embedding import PromptEmbedding
from app.models.anomaly_event import AnomalyEvent
from app.models.report import Report

__all__ = [
    "Base",
    "Provider",
    "LLMModel",
    "Request",
    "QualityScore",
    "Recommendation",
    "PromptEmbedding",
    "AnomalyEvent",
    "Report",
]

