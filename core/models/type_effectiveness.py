"""SQLAlchemy model for type effectiveness multipliers."""

from sqlalchemy import Column, ForeignKey, Integer, Numeric

from core.db.base import Base


class TypeEffectiveness(Base):
    """Effectiveness of one Pokémon type against another (0.0 to 2.0)."""

    __tablename__ = "type_effectiveness"

    attacking_type_id = Column(
        Integer, ForeignKey("type.id", ondelete="CASCADE"), primary_key=True
    )
    defending_type_id = Column(
        Integer, ForeignKey("type.id", ondelete="CASCADE"), primary_key=True
    )
    multiplier = Column(Numeric(3, 2), nullable=False)
