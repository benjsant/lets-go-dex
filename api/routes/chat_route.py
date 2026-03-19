"""REST endpoints for RAG chat assistant."""

import logging
import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from core.db.session import get_db
from core.schemas.chat import ChatRequest, ChatResponse

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/chat", tags=["assistant"])


@router.post("/", response_model=ChatResponse)
async def chat(request: ChatRequest, db: Session = Depends(get_db)):
    """Send a message to the RAG assistant."""
    from rag.agent import PokemonAssistant

    conversation_id = request.conversation_id or str(uuid.uuid4())

    try:
        assistant = PokemonAssistant(db=db)
        result = await assistant.ask(
            question=request.message,
            conversation_id=conversation_id,
        )
    except Exception as exc:
        logger.error("RAG assistant error: %s", exc, exc_info=True)
        raise HTTPException(
            status_code=503,
            detail="L'assistant est temporairement indisponible. Réessayez dans quelques instants.",
        )

    return ChatResponse(
        answer=result["answer"],
        sources=result.get("sources", []),
        conversation_id=conversation_id,
    )
