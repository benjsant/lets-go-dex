"""SQLAlchemy model for Pokemon species (Pokedex entries)."""

from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship

from core.db.base import Base


class PokemonSpecies(Base):
    """Pokémon species entity — canonical Pokédex reference."""

    __tablename__ = "pokemon_species"

    id = Column(Integer, primary_key=True)
    pokedex_number = Column(Integer, nullable=False, index=True)
    name_fr = Column(String(75), nullable=False)
    name_en = Column(String(75))

    pokemons = relationship(
        "Pokemon",
        back_populates="species",
        cascade="all, delete-orphan",
    )
    evolutions_from = relationship(
        "EvolutionCondition",
        foreign_keys="EvolutionCondition.from_species_id",
        back_populates="from_species",
        cascade="all, delete-orphan",
    )
    evolutions_to = relationship(
        "EvolutionCondition",
        foreign_keys="EvolutionCondition.to_species_id",
        back_populates="to_species",
        cascade="all, delete-orphan",
    )
