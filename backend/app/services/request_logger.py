"""
Request Logger service.

Responsible for persisting request telemetry to the PostgreSQL database.
Ensures we resolve provider/model entities from the DB, creating them on-the-fly
if they are not found, so telemetry logging is extremely resilient and never
blocks LLM execution.
"""

import logging
from datetime import datetime, timezone
from decimal import Decimal
from typing import Optional
import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.provider import Provider
from app.models.llm_model import LLMModel
from app.models.request import Request

logger = logging.getLogger(__name__)


class RequestLogger:
    """Telemetry logging service."""

    @staticmethod
    async def get_or_create_provider(session: AsyncSession, name: str) -> Provider:
        """Fetch provider by name, creating it if it doesn't exist."""
        result = await session.execute(select(Provider).where(Provider.name == name))
        provider = result.scalar_one_or_none()

        if not provider:
            provider = Provider(
                name=name,
                active=True,
            )
            session.add(provider)
            await session.flush()
            logger.info("Dynamically created provider: %s", name)

        return provider

    @staticmethod
    async def get_or_create_model(
        session: AsyncSession, provider_id: uuid.UUID, model_name: str
    ) -> LLMModel:
        """Fetch model by name and provider ID, creating it if it doesn't exist."""
        result = await session.execute(
            select(LLMModel).where(
                LLMModel.model_name == model_name,
                LLMModel.provider_id == provider_id,
            )
        )
        model = result.scalar_one_or_none()

        if not model:
            model = LLMModel(
                provider_id=provider_id,
                model_name=model_name,
                context_window=4096,  # Default fallback
                input_price=Decimal("0.0"),
                output_price=Decimal("0.0"),
                active=True,
            )
            session.add(model)
            await session.flush()
            logger.info("Dynamically created model: %s for provider ID: %s", model_name, provider_id)

        return model

    async def log_request(
        self,
        session: AsyncSession,
        provider_name: str,
        model_name: str,
        endpoint: str,
        prompt: str,
        response: Optional[str] = None,
        prompt_tokens: int = 0,
        completion_tokens: int = 0,
        total_tokens: int = 0,
        latency_ms: float = 0.0,
        estimated_cost: Decimal = Decimal("0.0"),
        status: str = "SUCCESS",
        error_message: Optional[str] = None,
    ) -> Request:
        """Save a single telemetry record in a new transaction.

        Parameters
        ----------
        session:
            SQLAlchemy AsyncSession.
        provider_name:
            Name of the provider (e.g. OpenAI, Gemini).
        model_name:
            Name of the model (e.g. gpt-4.1-mini).
        endpoint:
            Identifier of the client endpoint using the gateway.
        prompt:
            Text content of the prompt.
        response:
            Text content of the response.
        prompt_tokens:
            Count of prompt tokens.
        completion_tokens:
            Count of completion tokens.
        total_tokens:
            Sum of prompt + completion tokens.
        latency_ms:
            Round-trip time in milliseconds.
        estimated_cost:
            Calculated cost in decimal.
        status:
            Status of the call, "SUCCESS" or "ERROR".
        error_message:
            Error message details if status is "ERROR".

        Returns
        -------
        Request
            The created Request ORM instance.
        """
        logger.debug("Logging telemetry for provider=%s, model=%s", provider_name, model_name)

        try:
            # Resolve provider and model
            provider = await self.get_or_create_provider(session, provider_name)
            model = await self.get_or_create_model(session, provider.id, model_name)

            # Create request record
            request_record = Request(
                timestamp=datetime.now(timezone.utc),
                provider_id=provider.id,
                model_id=model.id,
                endpoint=endpoint,
                prompt=prompt,
                response=response,
                prompt_tokens=prompt_tokens,
                completion_tokens=completion_tokens,
                total_tokens=total_tokens,
                latency_ms=latency_ms,
                estimated_cost=estimated_cost,
                status=status,
                error_message=error_message,
            )
            session.add(request_record)
            await session.flush()  # Populates request_record.id without committing yet
            logger.info("Request telemetry logged successfully. ID: %s", request_record.id)
            return request_record
        except Exception as exc:
            logger.exception("Failed to write request telemetry to database")
            raise exc
