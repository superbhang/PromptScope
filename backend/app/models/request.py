"""
Request ORM model.

The central telemetry table — every LLM call that flows through the
gateway produces exactly one row here.  All analytics, AI advisor,
quality scoring, and anomaly detection modules read from this table.
"""

import uuid
from datetime import datetime, timezone
from decimal import Decimal
from typing import TYPE_CHECKING, Optional

from sqlalchemy import (
    DateTime,
    Float,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

if TYPE_CHECKING:
    from app.models.anomaly_event import AnomalyEvent
    from app.models.llm_model import LLMModel
    from app.models.prompt_embedding import PromptEmbedding
    from app.models.provider import Provider
    from app.models.quality_score import QualityScore


class Request(Base):
    """Core telemetry record for a single LLM call.

    Attributes
    ----------
    timestamp : datetime
        When the request was initiated (UTC).
    provider_id : uuid.UUID
        FK → ``providers.id``.
    model_id : uuid.UUID
        FK → ``models.id``.
    endpoint : str
        Caller-supplied identifier for the originating application endpoint.
    prompt : str
        The user prompt / messages sent to the LLM.
    response : str | None
        The LLM's response text (``None`` on error).
    prompt_tokens : int
        Number of input tokens.
    completion_tokens : int
        Number of output tokens.
    total_tokens : int
        ``prompt_tokens + completion_tokens``.
    latency_ms : float
        Round-trip time in milliseconds.
    estimated_cost : Decimal
        Estimated USD cost based on model pricing.
    status : str
        ``"SUCCESS"`` or ``"ERROR"``.
    error_message : str | None
        Error details when ``status == "ERROR"``.
    """

    __tablename__ = "requests"

    timestamp: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
        index=True,
    )
    provider_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("providers.id"),
        nullable=False,
        index=True,
    )
    model_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("models.id"),
        nullable=False,
        index=True,
    )
    endpoint: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        index=True,
    )
    prompt: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )
    response: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
    )
    prompt_tokens: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )
    completion_tokens: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )
    total_tokens: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )
    latency_ms: Mapped[float] = mapped_column(
        Float,
        default=0.0,
        nullable=False,
        index=True,
    )
    estimated_cost: Mapped[Decimal] = mapped_column(
        Numeric(12, 6),
        default=Decimal("0.0"),
        nullable=False,
    )
    status: Mapped[str] = mapped_column(
        String(20),
        default="SUCCESS",
        nullable=False,
        index=True,
    )
    error_message: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
    )

    # ── Relationships ────────────────────────────────────────────────────
    provider: Mapped["Provider"] = relationship(
        "Provider",
        back_populates="requests",
    )
    model: Mapped["LLMModel"] = relationship(
        "LLMModel",
        back_populates="requests",
    )
    quality_score: Mapped[Optional["QualityScore"]] = relationship(
        "QualityScore",
        back_populates="request",
        uselist=False,
        cascade="all, delete-orphan",
    )
    prompt_embedding: Mapped[Optional["PromptEmbedding"]] = relationship(
        "PromptEmbedding",
        back_populates="request",
        uselist=False,
        cascade="all, delete-orphan",
    )
    anomaly_events: Mapped[list["AnomalyEvent"]] = relationship(
        "AnomalyEvent",
        back_populates="request",
        cascade="all, delete-orphan",
    )
