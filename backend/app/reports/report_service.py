"""
Reports service.

Aggregates telemetry data and generates AI-summarized executive reports.
"""

import logging
from datetime import datetime
from typing import List

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.report import Report
from app.models.request import Request
from app.schemas.report import ReportGenerateRequest, ReportOut
from app.services.litellm_service import LiteLLMService
from app.config import get_settings

logger = logging.getLogger(__name__)


class ReportService:
    """Service for generating LLM-powered executive summaries."""

    async def generate_report(
        self, session: AsyncSession, litellm_service: LiteLLMService, payload: ReportGenerateRequest
    ) -> ReportOut:
        """Aggregate data for a timeframe and generate an executive summary."""
        
        # 1. Gather aggregates
        stmt = select(
            func.count(Request.id).label("total_requests"),
            func.sum(Request.estimated_cost).label("total_cost"),
            func.avg(Request.latency_ms).label("avg_latency"),
            func.sum(Request.prompt_tokens + Request.completion_tokens).label("total_tokens")
        ).where(
            Request.timestamp >= payload.start_date,
            Request.timestamp <= payload.end_date
        )
        result = await session.execute(stmt)
        row = result.first()
        
        if not row or row.total_requests == 0:
            raise ValueError("No telemetry data found for the specified time range.")

        total_requests = row.total_requests
        total_cost = row.total_cost or 0.0
        avg_latency = row.avg_latency or 0.0
        total_tokens = row.total_tokens or 0

        # 2. Ask LLM to generate summary
        system_prompt = (
            "You are an expert AI Operations Manager. You are provided with telemetry metrics "
            "for an LLM application. Your task is to write a concise, professional executive summary "
            "in Markdown format. Highlight key takeaways, cost efficiency, and any potential areas "
            "of concern based on the provided metrics. Do not include a title."
        )
        
        user_message = (
            f"Timeframe: {payload.start_date.strftime('%Y-%m-%d')} to {payload.end_date.strftime('%Y-%m-%d')}\n"
            f"Report Type: {payload.report_type.capitalize()}\n\n"
            f"Metrics:\n"
            f"- Total Requests: {total_requests:,}\n"
            f"- Total Cost: ${total_cost:.4f}\n"
            f"- Total Tokens: {total_tokens:,}\n"
            f"- Average Latency: {avg_latency:.2f} ms"
        )

        try:
            llm_response = await litellm_service.completion(
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message}
                ],
                model=get_settings().litellm_default_model,
                temperature=0.3
            )
            summary_text = llm_response.choices[0].message.content
        except Exception as e:
            logger.error("Failed to generate report summary: %s", e)
            raise ValueError("LLM generation failed.")

        # 3. Save to database
        report = Report(
            report_type=payload.report_type,
            start_date=payload.start_date,
            end_date=payload.end_date,
            summary_text=summary_text
        )
        session.add(report)
        await session.commit()
        await session.refresh(report)

        logger.info("Generated %s report (id=%s)", payload.report_type, report.id)
        return ReportOut.model_validate(report)

    async def list_reports(self, session: AsyncSession, limit: int = 50) -> List[ReportOut]:
        """Fetch historical reports."""
        stmt = select(Report).order_by(Report.created_at.desc()).limit(limit)
        result = await session.execute(stmt)
        return [ReportOut.model_validate(r) for r in result.scalars().all()]
