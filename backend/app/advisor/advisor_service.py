"""
AI Advisor service.

Analyses historical telemetry data and uses an LLM to generate actionable
recommendations for cost, latency, quality, and prompt optimisation.
"""

import json
import logging
from typing import List, Sequence

from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.models.provider import Provider
from app.models.recommendation import Recommendation
from app.models.request import Request
from app.schemas.advisor import RecommendationCreate, RecommendationOut
from app.services.litellm_service import LiteLLMService

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are an expert AI Operations Advisor analyzing telemetry from an LLM gateway.
Your task is to review the provided recent requests and generate actionable recommendations.
Categories must be one of: Cost, Latency, Quality, Prompt, Provider.
Output your recommendations strictly as a JSON array of objects with keys:
- title (string)
- description (string)
- category (string)
- confidence (float between 0.0 and 1.0)

Do not include markdown blocks or any other text outside the JSON array.
If no issues are found, return an empty array [].
"""

class AdvisorService:
    """Service for generating and managing AI recommendations."""

    async def generate_recommendations(
        self, session: AsyncSession, litellm_service: LiteLLMService
    ) -> int:
        """Analyze recent telemetry and generate recommendations.

        Fetches the last 50 requests, formats them into a context string,
        calls the LLM to generate recommendations, and saves them to the database.

        Returns
        -------
        int
            The number of new recommendations generated.
        """
        # 1. Fetch recent telemetry (last 50 requests)
        stmt = (
            select(Request)
            .options(joinedload(Request.provider), joinedload(Request.model))
            .order_by(desc(Request.timestamp))
            .limit(50)
        )
        result = await session.execute(stmt)
        requests: Sequence[Request] = result.scalars().all()

        if not requests:
            logger.info("No requests found to analyze.")
            return 0

        # 2. Build context string
        context_lines = ["Recent LLM Requests:"]
        for r in requests:
            provider_name = r.provider.name if r.provider else "Unknown"
            model_name = r.model.model_name if r.model else "Unknown"
            status = r.status
            latency = f"{r.latency_ms:.0f}ms" if r.latency_ms is not None else "N/A"
            cost = f"${r.estimated_cost:.6f}" if r.estimated_cost is not None else "N/A"
            tokens = r.total_tokens
            error = f" Error: {r.error_message}" if r.error_message else ""
            
            line = f"- [{provider_name}/{model_name}] {status} in {latency}, Cost: {cost}, Tokens: {tokens}.{error}"
            context_lines.append(line)
        
        user_content = "\\n".join(context_lines)

        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_content}
        ]

        # 3. Call LLM
        try:
            response = await litellm_service.completion(
                messages=messages,
                temperature=0.2, # Low temperature for more analytical/consistent output
                response_format={ "type": "json_object" } # Assuming LiteLLM handles this or we rely on the prompt
            )
            content = response.choices[0].message.content
        except Exception as e:
            logger.error("Failed to generate recommendations from LLM: %s", e)
            raise

        # 4. Parse JSON and save
        try:
            # Sometimes LLMs wrap JSON in markdown blocks even when told not to.
            content = content.strip()
            if content.startswith("```json"):
                content = content[7:-3].strip()
            elif content.startswith("```"):
                content = content[3:-3].strip()
            
            # If the response_format {"type": "json_object"} returns an object containing an array, handle it
            parsed = json.loads(content)
            
            if isinstance(parsed, dict):
                # Look for the array inside the dict
                for key, value in parsed.items():
                    if isinstance(value, list):
                        recs_data = value
                        break
                else:
                    recs_data = []
            else:
                recs_data = parsed if isinstance(parsed, list) else []

        except json.JSONDecodeError as e:
            logger.error("Failed to parse LLM recommendations JSON: %s. Content: %s", e, content)
            raise ValueError("Invalid JSON received from LLM") from e

        valid_recs = []
        for rd in recs_data:
            try:
                valid_recs.append(RecommendationCreate(**rd))
            except Exception as e:
                logger.warning("Skipping invalid recommendation: %s. Data: %s", e, rd)

        if not valid_recs:
            return 0

        # Save to DB
        new_recs = []
        for vr in valid_recs:
            rec = Recommendation(
                title=vr.title,
                description=vr.description,
                category=vr.category,
                confidence=vr.confidence,
                resolved=False
            )
            session.add(rec)
            new_recs.append(rec)
        
        await session.commit()
        logger.info("Generated and saved %d recommendations.", len(new_recs))
        return len(new_recs)

    async def get_recommendations(
        self, session: AsyncSession, include_resolved: bool = False
    ) -> List[RecommendationOut]:
        """Fetch recommendations from the database."""
        stmt = select(Recommendation).order_by(desc(Recommendation.created_at))
        if not include_resolved:
            stmt = stmt.where(Recommendation.resolved.is_(False))
        
        result = await session.execute(stmt)
        return [RecommendationOut.model_validate(r) for r in result.scalars().all()]

    async def resolve_recommendation(
        self, session: AsyncSession, recommendation_id: str
    ) -> RecommendationOut:
        """Mark a recommendation as resolved."""
        import uuid
        try:
            uid = uuid.UUID(recommendation_id)
        except ValueError:
            raise ValueError(f"Invalid recommendation ID format: {recommendation_id}")
            
        stmt = select(Recommendation).where(Recommendation.id == uid)
        result = await session.execute(stmt)
        rec = result.scalar_one_or_none()
        
        if not rec:
            raise ValueError(f"Recommendation {recommendation_id} not found")
        
        rec.resolved = True
        await session.commit()
        await session.refresh(rec)
        
        return RecommendationOut.model_validate(rec)
