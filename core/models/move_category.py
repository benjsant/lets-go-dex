"""SQLAlchemy model for move categories (Physical, Special, Status)."""

from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship

from core.db.base import Base


class MoveCategory(Base):
    """Pokémon move category entity."""

    __tablename__ = "move_category"

    id = Column(Integer, primary_key=True)
    name = Column(String(50), nullable=False, unique=True)

    moves = relationship("Move", back_populates="category")
