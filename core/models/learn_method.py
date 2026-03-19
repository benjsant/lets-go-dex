"""SQLAlchemy model for move learning methods."""

from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship

from core.db.base import Base


class LearnMethod(Base):
    """Pokémon move learning method (level_up, ct, move_tutor, etc.)."""

    __tablename__ = "learn_method"

    id = Column(Integer, primary_key=True)
    name = Column(String(50), nullable=False, unique=True)

    pokemon_moves = relationship("PokemonMove", back_populates="learn_method")
