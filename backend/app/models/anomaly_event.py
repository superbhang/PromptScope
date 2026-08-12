"""
AnomalyEvent ORM model.

Stores detected anomalies (e.g. cost spikes, high latency, high error rate).
Optionally links to a specific request ID that triggered it.
"""

import uuid
from datetime import datetime, timezone
from typing import TYPE_CHECKING, Optional

from sqlalchemy import Boolean, DateTime, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

if TYPE_CHECKING:
    from app.models.request import Request


class AnomalyEvent(Base):
    """Event representing a detected system or request anomaly.

    Attributes
    ----------
    event_time : datetime
        When the anomaly occurred.
    anomaly_type : str
        Type of anomaly (e.g. Cost, Latency, Errors).
    severity : str
        Severity level (e.g. Info, Warning, Critical).
    description : str
        Detailed description of the anomaly event.
    request_id : uuid.UUID | None
        Optional FK → ``requests.id``.
    resolved : bool
        Whether the anomaly event has been acknowledged and resolved.
    """

    __tablename__ = "anomaly_events"

    event_time: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
        index=True,
    )
    anomaly_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        index=True,
    )
    severity: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        index=True,
    )
    description: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )
    request_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("requests.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    resolved: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
        index=True,
    )

    # ── Relationships ────────────────────────────────────────────────────
    request: Mapped[Optional["Request"]] = relationship(
        "Request",
        back_populates="anomaly_events",
    )
