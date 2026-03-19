"""Phase 1: Initialize database schema and pgvector extension."""

from sqlalchemy import text

from core.db.session import engine
from core.models import Base


def run():
    """Create all tables and enable pgvector extension."""
    with engine.connect() as conn:
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        conn.commit()

    Base.metadata.create_all(bind=engine)
    print(f"  Created {len(Base.metadata.tables)} tables")
    for table_name in sorted(Base.metadata.tables.keys()):
        print(f"    - {table_name}")
