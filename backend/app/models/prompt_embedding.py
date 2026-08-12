"""
PromptEmbedding ORM model.

Stores prompt vector embeddings for semantic similarity search, duplicate
detection, and prompt clustering.
"""

import uuid
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, String, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

if TYPE_CHECKING:
    from app.models.request import Request


class PromptEmbedding(Base):
    """Semantic vector embedding for a logged prompt.

    Attributes
    ----------
    request_id : uuid.UUID
        FK → ``requests.id`` (one-to-one).
    embedding_model : str
        The model used to generate this embedding (e.g. ``text-embedding-3-small``).
    vector : list[float]
        The embedding vector values (stored as JSON array for dialect independence
        until pgvector is configured in Phase 6).
    """

    __tablename__ = "prompt_embeddings"

    request_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("requests.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True,
    )
    embedding_model: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )
    vector: Mapped[list[float]] = mapped_column(
        JSON,
        nullable=False,
    )

    # ── Relationships ────────────────────────────────────────────────────
    request: Mapped["Request"] = relationship(
        "Request",
        back_populates="prompt_embedding",
    )
