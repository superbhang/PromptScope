"""
Provider ORM model.

Represents an LLM provider (e.g. OpenAI, Gemini, Anthropic).  Every
request and model record references a provider, making this the root
entity for provider-level analytics.
"""

import uuid
from typing import TYPE_CHECKING, List, Optional

from sqlalchemy import Boolean, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

if TYPE_CHECKING:
    from app.models.llm_model import LLMModel
    from app.models.request import Request


class Provider(Base):
    """LLM provider entity.

    Attributes
    ----------
    name : str
        Unique provider identifier (e.g. ``"OpenAI"``).
    base_url : str | None
        Provider API base URL.
    active : bool
        Whether the provider is currently enabled.
    models : list[LLMModel]
        Models offered by this provider.
    requests : list[Request]
        Requests routed to this provider.
    """

    __tablename__ = "providers"

    name: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False,
        index=True,
    )
    base_url: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
    )
    active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )

    # ── Relationships ────────────────────────────────────────────────────
    models: Mapped[List["LLMModel"]] = relationship(
        "LLMModel",
        back_populates="provider",
        cascade="all, delete-orphan",
    )
    requests: Mapped[List["Request"]] = relationship(
        "Request",
        back_populates="provider",
    )
