"""SQLAlchemy model for Pokemon moves."""

from sqlalchemy import Column, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from core.db.base import Base


class Move(Base):
    """Pokémon move (attack or active ability)."""

    __tablename__ = "move"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    power = Column(Integer)
    accuracy = Column(Integer)
    description = Column(Text)
    category_id = Column(Integer, ForeignKey("move_category.id"), nullable=False)
    damage_type = Column(String(50))
    priority = Column(Integer, default=0, nullable=False)
    type_id = Column(Integer, ForeignKey("type.id"), nullable=False)

    category = relationship("MoveCategory", back_populates="moves")
    type = relationship("Type", back_populates="moves")
    pokemons = relationship("PokemonMove", back_populates="move", cascade="all, delete-orphan")
