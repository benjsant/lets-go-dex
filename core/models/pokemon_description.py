"""SQLAlchemy model for Pokemon descriptions (used by TTS)."""

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import relationship

from core.db.base import Base


class PokemonDescription(Base):
    """
    Pokémon description text and generated audio.

    Stores the textual description of a Pokémon (sourced from Pokédex entries)
    and the path to the generated TTS audio file.

    One Pokémon can have multiple descriptions (one per language).
    """

    __tablename__ = "pokemon_description"

    id = Column(Integer, primary_key=True)
    pokemon_id = Column(
        Integer, ForeignKey("pokemon.id", ondelete="CASCADE"), nullable=False, index=True
    )
    language = Column(String(10), nullable=False, default="fr")
    text = Column(Text, nullable=False)
    audio_path = Column(Text, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    pokemon = relationship("Pokemon", back_populates="descriptions")
