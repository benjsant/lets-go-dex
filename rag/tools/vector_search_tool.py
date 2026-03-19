"""Vector search tool for the RAG agent — semantic search over document chunks."""

import os

from sqlalchemy import text
from sqlalchemy.orm import Session

_embedding_model = None


def _get_model():
    """Load the sentence-transformers model once and reuse it across requests."""
    global _embedding_model
    if _embedding_model is None:
        from sentence_transformers import SentenceTransformer
        model_name = os.getenv("RAG_EMBEDDING_MODEL", "all-MiniLM-L6-v2")
        _embedding_model = SentenceTransformer(model_name)
    return _embedding_model


def search_documents(db: Session, query: str, top_k: int = 5) -> list[dict]:
    """Search document chunks by semantic similarity using pgvector.

    Embeds the query and finds the closest document chunks
    using cosine distance in pgvector.
    """
    query_embedding = _embed_text(query)
    if query_embedding is None:
        return _fallback_keyword_search(db, query, top_k)

    embedding_str = "[" + ",".join(str(x) for x in query_embedding) + "]"

    sql = text("""
        SELECT id, source, title, content,
               1 - (embedding <=> :embedding::vector) AS similarity
        FROM document_chunk
        WHERE embedding IS NOT NULL
        ORDER BY embedding <=> :embedding::vector
        LIMIT :top_k
    """)

    result = db.execute(sql, {"embedding": embedding_str, "top_k": top_k})
    return [
        {
            "id": row.id,
            "source": row.source,
            "title": row.title,
            "content": row.content,
            "similarity": float(row.similarity),
        }
        for row in result
    ]


def _embed_text(text: str) -> list[float] | None:
    """Embed text using sentence-transformers."""
    try:
        return _get_model().encode(text).tolist()
    except ImportError:
        return None


def _fallback_keyword_search(db: Session, query: str, top_k: int) -> list[dict]:
    """Fallback to keyword search when embeddings are unavailable."""
    sql = text("""
        SELECT id, source, title, content
        FROM document_chunk
        WHERE content ILIKE :pattern
        LIMIT :top_k
    """)
    result = db.execute(sql, {"pattern": f"%{query}%", "top_k": top_k})
    return [
        {
            "id": row.id,
            "source": row.source,
            "title": row.title,
            "content": row.content,
            "similarity": 0.5,
        }
        for row in result
    ]
