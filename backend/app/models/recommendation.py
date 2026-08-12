"""
Recommendation ORM model.

Stores AI-generated optimization suggestions (e.g. cost reduction,
prompt optimization) based on historical telemetry analysis.
"""

from sqlalchemy import Boolean, Float, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class Recommendation(Base):
    """AI generated recommendation entity.

    Attributes
    ----------
    title : str
        Short title summarizing the recommendation.
    description : str
        Detailed advice/explanation of the recommendation.
    category : str
        One of Cost, Latency, Quality, Prompt, Provider.
    confidence : float
        Confidence score of the suggestion (0.0 to 1.0).
    resolved : bool
        Whether the recommendation has been addressed.
    """

    __tablename__ = "recommendations"

    title: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )
    description: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )
    category: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        index=True,
    )
    confidence: Mapped[float] = mapped_column(
        Float,
        default=0.0,
        nullable=False,
    )
    resolved: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
        index=True,
    )
