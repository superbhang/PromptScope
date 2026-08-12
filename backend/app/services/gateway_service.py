"""
Gateway service.

Orchestrates the routing of completion requests to LiteLLM, measures latency,
calculates token costs, and invokes the RequestLogger to capture telemetry.
"""

import logging
import time
from decimal import Decimal
from typing import Any, Dict, List, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import Settings, get_settings
from app.models.llm_model import LLMModel
from app.models.provider import Provider
from app.models.request import Request
from app.schemas.chat import ChatMessage, ChatRequest, ChatResponse, TokenUsage
from app.services.litellm_service import LiteLLMService, get_litellm_service
from app.services.request_logger import RequestLogger

logger = logging.getLogger(__name__)


class GatewayService:
    """Service to handle core routing and telemetry logging."""

    def __init__(
        self,
        settings: Optional[Settings] = None,
        litellm_service: Optional[LiteLLMService] = None,
        request_logger: Optional[RequestLogger] = None,
    ) -> None:
        self.settings = settings or get_settings()
        self.litellm_service = litellm_service or get_litellm_service()
        self.request_logger = request_logger or RequestLogger()

    @staticmethod
    def _detect_provider(model: str) -> str:
        """Resolve the provider name based on the model string."""
        m_lower = model.lower()
        if m_lower.startswith("gpt") or m_lower.startswith("o1") or m_lower.startswith("openai/"):
            return "OpenAI"
        if m_lower.startswith("gemini") or m_lower.startswith("google/"):
            return "Gemini"
        if m_lower.startswith("claude") or m_lower.startswith("anthropic/"):
            return "Anthropic"
        if "/" in model:
            # LiteLLM format: 'provider/model-name'
            prov = model.split("/")[0].strip().title()
            if prov == "Openai":
                return "OpenAI"
            return prov
        return "OpenAI"  # Default fallback

    async def _get_model_pricing(
        self, session: AsyncSession, provider_name: str, model_name: str
    ) -> tuple[Decimal, Decimal]:
        """Fetch model token prices from the DB.

        Returns (input_price, output_price) per 1M tokens.
        """
        try:
            query = select(LLMModel).join(Provider).where(
                LLMModel.model_name == model_name,
                Provider.name == provider_name
            )
            result = await session.execute(query)
            model_record = result.scalar_one_or_none()
            if model_record:
                input_price = model_record.input_price or Decimal("0.0")
                output_price = model_record.output_price or Decimal("0.0")
                return input_price, output_price
        except Exception:
            logger.warning(
                "Could not fetch pricing for model %s (provider %s). Defaulting to 0.",
                model_name,
                provider_name,
            )
        return Decimal("0.0"), Decimal("0.0")

    def _calculate_cost(
        self, prompt_tokens: int, completion_tokens: int, input_price: Decimal, output_price: Decimal
    ) -> Decimal:
        """Calculate the estimated USD cost for the request based on prices per 1M tokens."""
        input_cost = (Decimal(prompt_tokens) * input_price) / Decimal("1000000")
        output_cost = (Decimal(completion_tokens) * output_price) / Decimal("1000000")
        return input_cost + output_cost

    async def execute_chat(
        self, session: AsyncSession, chat_req: ChatRequest
    ) -> ChatResponse:
        """Route the chat completion, time it, log to DB, and return the response."""
        target_model = chat_req.model or self.settings.litellm_default_model
        provider_name = self._detect_provider(target_model)

        # Standardize messages format for LiteLLM and serialization
        litellm_messages = [{"role": m.role, "content": m.content} for m in chat_req.messages]
        prompt_text = str(litellm_messages)

        start_time = time.perf_counter()

        # Build execution kwargs
        kwargs: Dict[str, Any] = {}
        if chat_req.temperature is not None:
            kwargs["temperature"] = chat_req.temperature
        if chat_req.max_tokens is not None:
            kwargs["max_tokens"] = chat_req.max_tokens

        try:
            # Execute completion
            response = await self.litellm_service.completion(
                messages=litellm_messages,
                model=target_model,
                **kwargs
            )
            end_time = time.perf_counter()
            latency_ms = (end_time - start_time) * 1000.0

            # Parse response choices and usage
            response_text = ""
            if response.choices and len(response.choices) > 0:
                response_text = response.choices[0].message.content or ""

            usage = getattr(response, "usage", None)
            prompt_tokens = getattr(usage, "prompt_tokens", 0) if usage else 0
            completion_tokens = getattr(usage, "completion_tokens", 0) if usage else 0
            total_tokens = getattr(usage, "total_tokens", 0) if usage else 0

            # Fetch model pricing and calculate cost
            input_price, output_price = await self._get_model_pricing(
                session, provider_name, target_model
            )
            estimated_cost = self._calculate_cost(
                prompt_tokens, completion_tokens, input_price, output_price
            )

            # Persist successful request telemetry
            request_record = await self.request_logger.log_request(
                session=session,
                provider_name=provider_name,
                model_name=target_model,
                endpoint=chat_req.endpoint,
                prompt=prompt_text,
                response=response_text,
                prompt_tokens=prompt_tokens,
                completion_tokens=completion_tokens,
                total_tokens=total_tokens,
                latency_ms=latency_ms,
                estimated_cost=estimated_cost,
                status="SUCCESS"
            )

            return ChatResponse(
                id=str(request_record.id),
                model=target_model,
                provider=provider_name,
                content=response_text,
                usage=TokenUsage(
                    prompt_tokens=prompt_tokens,
                    completion_tokens=completion_tokens,
                    total_tokens=total_tokens
                ),
                latency_ms=latency_ms,
                estimated_cost=float(estimated_cost)
            )

        except Exception as exc:
            # Calculate failure latency
            end_time = time.perf_counter()
            latency_ms = (end_time - start_time) * 1000.0

            # Persist failed request telemetry
            request_record = await self.request_logger.log_request(
                session=session,
                provider_name=provider_name,
                model_name=target_model,
                endpoint=chat_req.endpoint,
                prompt=prompt_text,
                response=None,
                prompt_tokens=0,
                completion_tokens=0,
                total_tokens=0,
                latency_ms=latency_ms,
                estimated_cost=Decimal("0.0"),
                status="ERROR",
                error_message=str(exc)
            )

            # Re-raise the exception to be handled by FastAPI's middleware or handlers
            raise exc
