"""Shared utilities for database guards."""

from sqlalchemy.orm import Session


def get_one_or_none(query):
    """Safely execute a SQLAlchemy one_or_none query."""
    try:
        return query.one_or_none()
    except Exception:
        return None


def commit_if_needed(session: Session, auto_commit: bool):
    """Commit the current transaction if auto_commit is enabled."""
    if auto_commit:
        session.commit()
