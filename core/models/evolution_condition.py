"""SQLAlchemy model for Pokemon evolution conditions."""

from sqlalchemy import Column, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import relationship

from core.db.base import Base


class EvolutionCondition(Base):
    """Evolution condition linking a pre-evolution to its evolved form."""

    __tablename__ = "evolution_condition"

    id = Column(Integer, primary_key=True)
    from_species_id = Column(
        Integer,
        ForeignKey("pokemon_species.id", ondelete="CASCADE"),
        nullable=False,
    )
    to_species_id = Column(
        Integer,
        ForeignKey("pokemon_species.id", ondelete="CASCADE"),
        nullable=False,
    )
    trigger = Column(String(50), nullable=False)  # level_up, use_item, trade, friendship
    min_level = Column(Integer, nullable=True)
    item_name = Column(String(100), nullable=True)     # PokeAPI slug (e.g. fire-stone)
    item_name_fr = Column(String(100), nullable=True)  # French display name

    from_species = relationship("PokemonSpecies", foreign_keys=[from_species_id])
    to_species = relationship("PokemonSpecies", foreign_keys=[to_species_id])

    __table_args__ = (
        UniqueConstraint("from_species_id", "to_species_id", name="uq_evolution_condition"),
    )
