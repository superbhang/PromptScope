"""
Pytest configuration and global fixtures.

Sets up an in-memory SQLite database for fast unit testing, overrides the
FastAPI database session dependency, and provides a mock LiteLLM client
so that no external API keys are required for test runs.
"""

import asyncio
from typing import AsyncGenerator, Generator
from decimal import Decimal
from unittest.mock import MagicMock
import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.main import app
from app.models.base import Base
from app.dependencies import get_db_session, get_litellm_service_dep
from app.database.seed import seed_database
from app.services.litellm_service import LiteLLMService


# Use standard asyncio loop scope for tests
@pytest.fixture(scope="session")
def event_loop() -> Generator[asyncio.AbstractEventLoop, None, None]:
    """Create a session-scoped event loop."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture(scope="function")
async def test_engine():

    """Create a session-scoped SQLite database engine."""
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    await engine.dispose()


@pytest_asyncio.fixture(scope="function")
async def db_session(test_engine) -> AsyncGenerator[AsyncSession, None]:
    """Provide a functional database session that wraps operations in a transaction."""
    session_factory = async_sessionmaker(
        bind=test_engine, class_=AsyncSession, expire_on_commit=False
    )
    async with session_factory() as session:
        # Seed default models/providers for test stability
        await seed_database(session)
        yield session

        # Rollback everything after test finishes to keep database clean
        await session.rollback()


@pytest.fixture(scope="function")
def mock_litellm() -> LiteLLMService:
    """Mock the LiteLLMService to return dummy chat responses without internet calls."""
    class FakeUsage:
        prompt_tokens = 15
        completion_tokens = 20
        total_tokens = 35

    class FakeChoice:
        class FakeMessage:
            content = "This is a mock response content generated for unit testing."
        message = FakeMessage()

    class FakeResponse:
        choices = [FakeChoice()]
        usage = FakeUsage()

    mock_service = MagicMock(spec=LiteLLMService)
    # Async mock for completion method
    async def mock_completion(*args, **kwargs):
        return FakeResponse()
    mock_service.completion = mock_completion
    return mock_service


@pytest_asyncio.fixture(scope="function")
async def client(db_session, mock_litellm) -> AsyncGenerator[AsyncClient, None]:
    """Provide an HTTP client configured to request the FastAPI application with mocked DI."""
    # Override database session dependency to use testing session
    async def _override_get_db_session():
        yield db_session

    # Override LiteLLM service to use mocked client
    def _override_get_litellm_service():
        return mock_litellm

    app.dependency_overrides[get_db_session] = _override_get_db_session
    app.dependency_overrides[get_litellm_service_dep] = _override_get_litellm_service

    # Build client using ASGI Transport
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test"
    ) as async_client:
        yield async_client

    # Clean up overrides
    app.dependency_overrides.clear()
