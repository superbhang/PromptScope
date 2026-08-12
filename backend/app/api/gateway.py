"""
LLM Gateway API endpoint.

Provides a unified ``POST /chat`` route that accepts chat requests,
routes them to the requested provider/model, and automatically logs
telemetry to the database.
"""

import logging
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_db_session, get_gateway_service_dep
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.gateway_service import GatewayService

logger = logging.getLogger(__name__)

router = APIRouter(tags=["Gateway"])


@router.post(
    "/chat",
    response_model=ChatResponse,
    status_code=status.HTTP_200_OK,
    summary="Route chat request to LLM and log telemetry",
)
async def route_chat(
    chat_req: ChatRequest,
    db: AsyncSession = Depends(get_db_session),
    gateway_service: GatewayService = Depends(get_gateway_service_dep),
) -> ChatResponse:
    """Accept chat prompt, route to provider, log telemetry, and return response.

    If routing or completion fails, the gateway logs the error telemetry and
    returns a 500 Internal Server Error (or appropriate downstream code).
    """
    logger.info(
        "Received gateway chat request: endpoint=%s, model=%s",
        chat_req.endpoint,
        chat_req.model or "default",
    )
    try:
        response = await gateway_service.execute_chat(session=db, chat_req=chat_req)
        return response
    except Exception as exc:
        logger.error("Error processing gateway chat request: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Gateway failed to execute LLM request: {exc}",
        )
