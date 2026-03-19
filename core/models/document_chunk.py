"""SQLAlchemy model for RAG document chunks with pgvector embeddings."""

from pgvector.sqlalchemy import Vector
from sqlalchemy import Column, DateTime, Integer, String, Text, func

from core.db.base import Base


class DocumentChunk(Base):
    """
    Document chunk for RAG vector search.

    Stores text chunks from various sources (Pokédex entries, guides, tips)
    with their vector embeddings for semantic search.
    """

    __tablename__ = "document_chunk"

    id = Column(Integer, primary_key=True)
    source = Column(String(100), nullable=False, index=True)
    source_url = Column(Text, nullable=True)
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)
    embedding = Column(Vector(384), nullable=True)
    metadata_ = Column("metadata", Text, nullable=True)
    created_at = Column(DateTime, server_default=func.now())

