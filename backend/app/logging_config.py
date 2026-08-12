"""
Structured logging configuration for LLM Observatory.

Configures the Python logging subsystem to emit JSON-formatted log records
so that container log aggregators (Docker, CloudWatch, etc.) can parse them
without custom regex.

Usage::

    from app.logging_config import setup_logging
    setup_logging(log_level="INFO")

After calling ``setup_logging()``, any standard ``logging.getLogger(name)``
call will produce structured output.
"""

import logging
import logging.config
import sys
from typing import Optional


def setup_logging(log_level: Optional[str] = None) -> None:
    """Initialise the root logger with a structured JSON formatter.

    Parameters
    ----------
    log_level:
        One of ``DEBUG``, ``INFO``, ``WARNING``, ``ERROR``, ``CRITICAL``.
        Falls back to ``INFO`` when *None* or an invalid value is supplied.
    """
    level = getattr(logging, (log_level or "INFO").upper(), logging.INFO)

    config = {
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {
            "structured": {
                "format": (
                    '{"time":"%(asctime)s",'
                    '"level":"%(levelname)s",'
                    '"logger":"%(name)s",'
                    '"message":"%(message)s"}'
                ),
                "datefmt": "%Y-%m-%dT%H:%M:%S%z",
            },
        },
        "handlers": {
            "console": {
                "class": "logging.StreamHandler",
                "stream": "ext://sys.stdout",
                "formatter": "structured",
                "level": level,
            },
        },
        "root": {
            "level": level,
            "handlers": ["console"],
        },
        # Quieten noisy third-party loggers
        "loggers": {
            "uvicorn": {"level": "INFO", "propagate": False, "handlers": ["console"]},
            "uvicorn.error": {"level": "INFO", "propagate": False, "handlers": ["console"]},
            "uvicorn.access": {"level": "WARNING", "propagate": False, "handlers": ["console"]},
            "sqlalchemy.engine": {"level": "WARNING", "propagate": False, "handlers": ["console"]},
            "litellm": {"level": "WARNING", "propagate": False, "handlers": ["console"]},
            "httpx": {"level": "WARNING", "propagate": False, "handlers": ["console"]},
        },
    }

    logging.config.dictConfig(config)

    logger = logging.getLogger(__name__)
    logger.info(
        "Logging initialised at %s level",
        logging.getLevelName(level),
    )
