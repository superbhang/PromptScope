"""
Report ORM model.

Stores AI-generated executive summaries based on aggregated telemetry data.
"""

from datetime import datetime, timezone

from sqlalchemy import DateTime, Enum, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class Report(Base):
    """An AI-generated executive summary report.

    Attributes
    ----------
    report_type : str
        The type of report (daily, weekly, monthly).
    start_date : datetime
        The start date of the reporting period.
    end_date : datetime
        The end date of the reporting period.
    summary_text : str
        The full AI-generated executive summary text in markdown.
    """

    __tablename__ = "reports"

    report_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )
    start_date: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )
    end_date: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )
    summary_text: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )
