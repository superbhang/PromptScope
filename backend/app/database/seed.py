"""
Database seeding utility.

Populates the database with initial LLM providers and models, including context window
sizes and estimated pricing per 1M tokens. This makes cost calculations functional
immediately on boot.
"""

import logging
from decimal import Decimal
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.provider import Provider
from app.models.llm_model import LLMModel

logger = logging.getLogger(__name__)

# Core seeding data
SEED_DATA = {
    "OpenAI": {
        "base_url": "https://api.openai.com/v1",
        "models": [
            {
                "model_name": "gpt-4.1-mini",
                "context_window": 128000,
                "input_price": Decimal("0.15"),   # $0.15 per 1M tokens
                "output_price": Decimal("0.60"),  # $0.60 per 1M tokens
            },
            {
                "model_name": "gpt-4o",
                "context_window": 128000,
                "input_price": Decimal("2.50"),   # $2.50 per 1M tokens
                "output_price": Decimal("10.00"), # $10.00 per 1M tokens
            }
        ]
    },
    "Gemini": {
        "base_url": "https://generativelanguage.googleapis.com",
        "models": [
            {
                "model_name": "gemini-1.5-flash",
                "context_window": 1048576,
                "input_price": Decimal("0.075"),  # $0.075 per 1M tokens
                "output_price": Decimal("0.30"),  # $0.30 per 1M tokens
            },
            {
                "model_name": "gemini-1.5-pro",
                "context_window": 2097152,
                "input_price": Decimal("1.25"),   # $1.25 per 1M tokens
                "output_price": Decimal("5.00"),   # $5.00 per 1M tokens
            }
        ]
    },
    "Anthropic": {
        "base_url": "https://api.anthropic.com/v1",
        "models": [
            {
                "model_name": "claude-3-5-sonnet",
                "context_window": 200000,
                "input_price": Decimal("3.00"),   # $3.00 per 1M tokens
                "output_price": Decimal("15.00"),  # $15.00 per 1M tokens
            }
        ]
    }
}


async def seed_database(session: AsyncSession) -> None:
    """Idempotently seed standard providers and models."""
    logger.info("Starting database seeding...")

    for provider_name, provider_info in SEED_DATA.items():
        # Check if provider exists
        result = await session.execute(
            select(Provider).where(Provider.name == provider_name)
        )
        provider = result.scalar_one_or_none()

        if not provider:
            provider = Provider(
                name=provider_name,
                base_url=provider_info["base_url"],
                active=True
            )
            session.add(provider)
            await session.flush()
            logger.info("Seeded provider: %s", provider_name)
        else:
            logger.debug("Provider %s already exists", provider_name)

        # Seed models for this provider
        for model_data in provider_info["models"]:
            model_name = model_data["model_name"]
            # Check if model exists
            m_result = await session.execute(
                select(LLMModel).where(
                    LLMModel.model_name == model_name,
                    LLMModel.provider_id == provider.id
                )
            )
            model = m_result.scalar_one_or_none()

            if not model:
                model = LLMModel(
                    provider_id=provider.id,
                    model_name=model_name,
                    context_window=model_data["context_window"],
                    input_price=model_data["input_price"],
                    output_price=model_data["output_price"],
                    active=True
                )
                session.add(model)
                logger.info("Seeded model: %s under provider %s", model_name, provider_name)
            else:
                logger.debug("Model %s already exists under provider %s", model_name, provider_name)

    await session.commit()
    logger.info("Database seeding completed.")
