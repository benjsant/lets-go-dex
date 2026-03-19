"""SQLAlchemy model for Pokemon type associations."""

from sqlalchemy import Column, ForeignKey, Integer
from sqlalchemy.orm import relationship

from core.db.base import Base


class PokemonType(Base):
    """Association between a Pokémon and its elemental types (slot 1 or 2)."""

    __tablename__ = "pokemon_type"

    pokemon_id = Column(
        Integer, ForeignKey("pokemon.id", ondelete="CASCADE"), primary_key=True
    )
    type_id = Column(Integer, ForeignKey("type.id"), nullable=False)
    slot = Column(Integer, primary_key=True)

    pokemon = relationship("Pokemon", back_populates="types")
    type = relationship("Type")
