"""SQLAlchemy model for elemental Pokemon types."""

from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship

from core.db.base import Base


class Type(Base):
    """Elemental Pokémon type (Fire, Water, Grass, etc.)."""

    __tablename__ = "type"

    id = Column(Integer, primary_key=True)
    name = Column(String(50), nullable=False)

    moves = relationship("Move", back_populates="type")
