"""
Pydantic schemas for Reports.
"""

import uuid
from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field


class ReportGenerateRequest(BaseModel):
    """Payload to trigger report generation."""
    report_type: Literal['daily', 'weekly', 'monthly'] = Field(..., description="The timeframe of the report.")
    start_date: datetime = Field(..., description="Start date of the reporting period.")
    end_date: datetime = Field(..., description="End date of the reporting period.")


class ReportOut(BaseModel):
    """Schema representing an AI-generated report."""
    id: uuid.UUID
    report_type: str
    start_date: datetime
    end_date: datetime
    summary_text: str
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)
