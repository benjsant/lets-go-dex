"""SQLAlchemy model for Pokemon (specific form instances)."""

from sqlalchemy import Column, ForeignKey, Integer, Numeric, String, Text, UniqueConstraint
from sqlalchemy.orm import relationship

from core.db.base import Base


class Pokemon(Base):
    """Pokémon entity representing a specific form of a species."""

    __tablename__ = "pokemon"

    id = Column(Integer, primary_key=True)
    species_id = Column(
        Integer,
        ForeignKey("pokemon_species.id", ondelete="CASCADE"),
        nullable=False,
    )
    name_pokeapi = Column(String(100), nullable=False, unique=True)
    name_pokepedia = Column(String(150), nullable=False)
    form_id = Column(Integer, ForeignKey("form.id", ondelete="CASCADE"), nullable=False)
    height_m = Column(Numeric(5, 2), nullable=False)
    weight_kg = Column(Numeric(5, 2), nullable=False)
    sprite_url = Column(Text)

    species = relationship("PokemonSpecies", back_populates="pokemons")
    stats = relationship(
        "PokemonStat", back_populates="pokemon", uselist=False, cascade="all, delete-orphan"
    )
    types = relationship("PokemonType", back_populates="pokemon", cascade="all, delete-orphan")
    moves = relationship("PokemonMove", back_populates="pokemon", cascade="all, delete-orphan")
    form = relationship("Form", back_populates="pokemons")
    descriptions = relationship(
        "PokemonDescription", back_populates="pokemon", cascade="all, delete-orphan"
    )

    __table_args__ = (
        UniqueConstraint("species_id", "form_id", name="uq_species_form"),
    )
