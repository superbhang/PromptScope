"""
LiteLLM service wrapper.

Provides a thin, injectable abstraction over the ``litellm`` library.
All LLM provider calls in the application go through this service so that
API-key configuration, error handling, and logging are centralised.

This module does **not** contain business logic — it is a configured client
that later services (gateway, AI advisor, quality engine) will depend on.
"""

import logging
from typing import Any, Dict, List, Optional

import litellm
from litellm import ModelResponse

from app.config import Settings, get_settings

logger = logging.getLogger(__name__)


class LiteLLMService:
    """Configured LiteLLM client singleton.

    Parameters
    ----------
    settings:
        Application settings instance.  When *None* the global singleton
        returned by ``get_settings()`` is used.
    """

    def __init__(self, settings: Optional[Settings] = None) -> None:
        self._settings = settings or get_settings()
        self._configure_provider_keys()
        self._default_model = self._settings.litellm_default_model

        # Suppress LiteLLM's own verbose logging; we handle errors ourselves.
        litellm.suppress_debug_info = True

        logger.info(
            "LiteLLMService initialised (default_model=%s)",
            self._default_model,
        )

    def _configure_provider_keys(self) -> None:
        """Push API keys from settings into the litellm module globals.

        LiteLLM reads provider keys from module-level attributes such as
        ``litellm.openai_key``.  Setting them once here avoids passing keys
        on every call.
        """
        if getattr(self._settings, "gemini_api_key", None):
            litellm.gemini_key = self._settings.gemini_api_key
            logger.info("Gemini API key configured.")

        if getattr(self._settings, "groq_api_key", None):
            import os
            os.environ["GROQ_API_KEY"] = self._settings.groq_api_key
            logger.info("Groq API key configured.")

        if getattr(self._settings, "openai_api_key", None):
            litellm.openai_key = self._settings.openai_api_key
            logger.info("OpenAI API key configured.")

        if getattr(self._settings, "anthropic_api_key", None):
            litellm.anthropic_key = self._settings.anthropic_api_key
            logger.info("Anthropic API key configured.")

    async def completion(
        self,
        messages: List[Dict[str, str]],
        model: Optional[str] = None,
        **kwargs: Any,
    ) -> ModelResponse:
        """Send a chat completion request via LiteLLM.

        Parameters
        ----------
        messages:
            OpenAI-style list of message dicts (``role`` + ``content``).
        model:
            Model identifier (e.g. ``"gpt-4.1-mini"``).  Falls back to the
            default model from settings when *None*.
        **kwargs:
            Additional keyword arguments forwarded to
            ``litellm.acompletion`` (e.g. ``temperature``, ``max_tokens``).

        Returns
        -------
        ModelResponse
            Normalised LiteLLM response object.

        Raises
        ------
        litellm.exceptions.APIError
            Re-raised after logging so callers can handle provider errors.
        """
        target_model = model or self._default_model

        logger.info(
            "LiteLLM completion request (model=%s, messages=%d)",
            target_model,
            len(messages),
        )

        try:
            response: ModelResponse = await litellm.acompletion(
                model=target_model,
                messages=messages,
                **kwargs,
            )
            logger.info(
                "LiteLLM completion success (model=%s, usage=%s)",
                target_model,
                getattr(response, "usage", None),
            )
            return response

        except Exception:
            logger.exception(
                "LiteLLM completion failed (model=%s)",
                target_model,
            )
            raise

    async def embedding(
        self,
        input_text: str,
        model: str = "text-embedding-3-small",
        **kwargs: Any,
    ) -> List[float]:
        """Generate a vector embedding for the input text.

        Parameters
        ----------
        input_text:
            The text to embed.
        model:
            The embedding model to use. Defaults to text-embedding-3-small.
            
        Returns
        -------
        List[float]
            The embedding vector.
        """
        logger.info("LiteLLM embedding request (model=%s)", model)
        
        try:
            response = await litellm.aembedding(
                model=model,
                input=input_text,
                **kwargs,
            )
            logger.info("LiteLLM embedding success (model=%s)", model)
            return response.data[0]["embedding"]
        except Exception:
            logger.exception("LiteLLM embedding failed (model=%s)", model)
            raise



# ── Module-level singleton ───────────────────────────────────────────────

_instance: Optional[LiteLLMService] = None


def get_litellm_service() -> LiteLLMService:
    """Return (or create) the global LiteLLMService singleton."""
    global _instance
    if _instance is None:
        _instance = LiteLLMService()
    return _instance


def init_litellm_service(settings: Optional[Settings] = None) -> LiteLLMService:
    """Explicitly initialise the LiteLLMService singleton.

    Useful during application startup to fail fast if keys are missing.
    """
    global _instance
    _instance = LiteLLMService(settings=settings)
    return _instance
