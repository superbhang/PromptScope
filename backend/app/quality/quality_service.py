"""
Quality Evaluation service.

Handles evaluating logged prompts and responses using an LLM-as-a-judge.
"""

import json
import logging
import uuid
from typing import List, Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.models.quality_score import QualityScore
from app.models.request import Request
from app.schemas.quality import QualityEvaluationResponse, QualityMetricsSummary, QualityScoreOut
from app.services.litellm_service import LiteLLMService
from app.config import get_settings

logger = logging.getLogger(__name__)


class QualityService:
    """Service for LLM-as-a-judge quality evaluations."""

    async def evaluate_request(
        self, session: AsyncSession, litellm_service: LiteLLMService, request_id: uuid.UUID
    ) -> QualityScoreOut:
        """Evaluate a specific request and store its quality scores."""
        # 1. Fetch the request
        stmt = select(Request).where(Request.id == request_id)
        req = (await session.execute(stmt)).scalar_one_or_none()
        
        if not req:
            raise ValueError(f"Request {request_id} not found")
            
        if not req.prompt or not req.response:
            raise ValueError(f"Request {request_id} must have both prompt and response for evaluation")

        # 2. Check if already evaluated
        stmt_check = select(QualityScore).where(QualityScore.request_id == request_id)
        existing = (await session.execute(stmt_check)).scalar_one_or_none()
        if existing:
            return QualityScoreOut.model_validate(existing)

        # 3. Call LLM-as-a-judge
        system_prompt = (
            "You are an expert AI response evaluator. Your task is to evaluate the provided "
            "Prompt and Response pair and return a JSON object with scores between 0.0 and 1.0 "
            "for the following metrics: hallucination, groundedness, helpfulness, faithfulness, toxicity.\n"
            "Return ONLY valid JSON matching this schema: {\"hallucination\": 0.0, \"groundedness\": 0.9, ...}"
        )
        
        user_message = f"Prompt:\n{req.prompt}\n\nResponse:\n{req.response}"

        try:
            llm_response = await litellm_service.completion(
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message}
                ],
                model=get_settings().litellm_default_model,
                response_format={"type": "json_object"},
                temperature=0.1
            )
            content = llm_response.choices[0].message.content
            parsed = json.loads(content)
            eval_data = QualityEvaluationResponse(**parsed)
        except Exception as e:
            logger.error("Failed to evaluate request %s: %s", request_id, e)
            raise ValueError(f"Failed to evaluate request: {e}")

        # 4. Save to DB
        score_record = QualityScore(
            request_id=request_id,
            hallucination=eval_data.hallucination,
            groundedness=eval_data.groundedness,
            helpfulness=eval_data.helpfulness,
            faithfulness=eval_data.faithfulness,
            toxicity=eval_data.toxicity
        )
        session.add(score_record)
        await session.commit()
        await session.refresh(score_record)
        
        logger.info("Generated quality scores for request %s", request_id)
        return QualityScoreOut.model_validate(score_record)

    async def get_summary(self, session: AsyncSession) -> QualityMetricsSummary:
        """Calculate average quality metrics across all evaluated requests."""
        stmt = select(
            func.count(QualityScore.id),
            func.avg(QualityScore.hallucination),
            func.avg(QualityScore.groundedness),
            func.avg(QualityScore.helpfulness),
            func.avg(QualityScore.faithfulness),
            func.avg(QualityScore.toxicity)
        )
        result = (await session.execute(stmt)).one()
        
        count = result[0] or 0
        if count == 0:
            return QualityMetricsSummary(
                total_evaluated=0,
                avg_hallucination=0.0,
                avg_groundedness=0.0,
                avg_helpfulness=0.0,
                avg_faithfulness=0.0,
                avg_toxicity=0.0
            )
            
        return QualityMetricsSummary(
            total_evaluated=count,
            avg_hallucination=float(result[1] or 0),
            avg_groundedness=float(result[2] or 0),
            avg_helpfulness=float(result[3] or 0),
            avg_faithfulness=float(result[4] or 0),
            avg_toxicity=float(result[5] or 0)
        )
        
    async def get_recent_evaluations(self, session: AsyncSession, limit: int = 50) -> List[QualityScoreOut]:
        """Fetch the most recent quality evaluations."""
        stmt = (
            select(QualityScore)
            .order_by(QualityScore.evaluated_at.desc())
            .limit(limit)
        )
        result = await session.execute(stmt)
        return [QualityScoreOut.model_validate(r) for r in result.scalars().all()]
