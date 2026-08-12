"""
QualityScore ORM model.

Stores LLM-evaluated quality metrics for a given request.  Each request
has at most one quality score record (one-to-one relationship).
"""

import uuid
from datetime import datetime, timezone
from typing import TYPE_CHECKING, Optional

from sqlalchemy import DateTime, Float, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

if TYPE_CHECKING:
    from app.models.request import Request


class QualityScore(Base):
    """Quality evaluation scores for a single LLM response.

    Attributes
    ----------
    request_id : uuid.UUID
        FK → ``requests.id`` (one-to-one).
    hallucination : float | None
        Score 0.0–1.0 indicating hallucination severity.
    groundedness : float | None
        Score 0.0–1.0 indicating how grounded the response is.
    helpfulness : float | None
        Score 0.0–1.0 indicating response helpfulness.
    faithfulness : float | None
        Score 0.0–1.0 indicating faithfulness to the prompt.
    toxicity : float | None
        Score 0.0–1.0 indicating toxicity level.
    evaluated_at : datetime
        When the evaluation was performed.
    """

    __tablename__ = "quality_scores"

    request_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("requests.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True,
    )
    hallucination: Mapped[Optional[float]] = mapped_column(
        Float,
        nullable=True,
    )
    groundedness: Mapped[Optional[float]] = mapped_column(
        Float,
        nullable=True,
    )
    helpfulness: Mapped[Optional[float]] = mapped_column(
        Float,
        nullable=True,
    )
    faithfulness: Mapped[Optional[float]] = mapped_column(
        Float,
        nullable=True,
    )
    toxicity: Mapped[Optional[float]] = mapped_column(
        Float,
        nullable=True,
    )
    evaluated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    # ── Relationships ────────────────────────────────────────────────────
    request: Mapped["Request"] = relationship(
        "Request",
        back_populates="quality_score",
    )
