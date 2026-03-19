"""Pydantic schemas for RAG chat API."""

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)
    conversation_id: str | None = None


class SourceDocument(BaseModel):
    title: str
    source: str
    content_preview: str


class ChatResponse(BaseModel):
    answer: str
    sources: list[SourceDocument] = []
    conversation_id: str
