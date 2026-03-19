"""SQLAlchemy model for Pokemon forms (Base, Mega, Alola, etc.)."""

from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship

from core.db.base import Base


class Form(Base):
    """Pokémon form entity (Base, Mega, Alola, Starter)."""

    __tablename__ = "form"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False, unique=True)

    pokemons = relationship("Pokemon", back_populates="form")
