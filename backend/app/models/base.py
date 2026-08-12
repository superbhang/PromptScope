"""
SQLAlchemy declarative base and common column mixins.

Every ORM model in the project should inherit from ``Base`` defined here.
The ``Base`` class includes:

* A UUID primary key (``id``).
* A ``created_at`` timestamp defaulting to ``utcnow``.

Using a shared ``Base`` ensures Alembic's ``target_metadata`` can discover
all models for autogeneration.
"""

import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """Abstract declarative base for all ORM models.

    Attributes
    ----------
    id : uuid.UUID
        Auto-generated UUID4 primary key.
    created_at : datetime
        Row creation timestamp in UTC.
    """

    __abstract__ = True

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
