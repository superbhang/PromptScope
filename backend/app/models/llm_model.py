"""
LLM Model ORM model.

Represents a specific model offered by a provider (e.g. ``gpt-4.1-mini``
from OpenAI).  Stores pricing information used by the gateway to calculate
``estimated_cost`` on every request.

Named ``llm_model.py`` to avoid shadowing Python's built-in ``model``
module and Pydantic's ``BaseModel``.
"""

import uuid
from decimal import Decimal
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import Boolean, ForeignKey, Integer, Numeric, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

if TYPE_CHECKING:
    from app.models.provider import Provider
    from app.models.request import Request


class LLMModel(Base):
    """LLM model entity.

    Attributes
    ----------
    provider_id : uuid.UUID
        FK → ``providers.id``.
    model_name : str
        Model identifier string (e.g. ``"gpt-4.1-mini"``).
    context_window : int | None
        Maximum context length in tokens.
    input_price : Decimal | None
        Price per 1 M input tokens (USD).
    output_price : Decimal | None
        Price per 1 M output tokens (USD).
    active : bool
        Whether the model is currently available.
    provider : Provider
        Parent provider relationship.
    requests : list[Request]
        Requests that used this model.
    """

    __tablename__ = "models"

    provider_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("providers.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    model_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        index=True,
    )
    context_window: Mapped[Optional[int]] = mapped_column(
        Integer,
        nullable=True,
    )
    input_price: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(12, 6),
        nullable=True,
    )
    output_price: Mapped[Optional[Decimal]] = mapped_column(
        Numeric(12, 6),
        nullable=True,
    )
    active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )

    # ── Relationships ────────────────────────────────────────────────────
    provider: Mapped["Provider"] = relationship(
        "Provider",
        back_populates="models",
    )
    requests: Mapped[List["Request"]] = relationship(
        "Request",
        back_populates="model",
    )
