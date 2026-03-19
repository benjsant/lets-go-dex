"""Pydantic schemas for Type API responses."""

from pydantic import BaseModel


class TypeSchema(BaseModel):
    id: int
    name: str

    model_config = {"from_attributes": True}


class TypeEffectivenessSchema(BaseModel):
    attacking_type: str
    defending_type: str
    multiplier: float

    model_config = {"from_attributes": True}


class TypeMatchupEntrySchema(BaseModel):
    """A single type with its effectiveness multiplier."""

    type_name: str
    multiplier: float


class TypeDetailSchema(BaseModel):
    """Full type detail with offensive and defensive matchups."""

    id: int
    name: str
    # Offensive: when this type attacks
    super_effective_against: list[str] = []    # ×2
    not_effective_against: list[str] = []      # ×0.5
    no_effect_against: list[str] = []          # ×0
    # Defensive: when this type defends
    weak_to: list[str] = []                    # ×2
    resistant_to: list[str] = []               # ×0.5
    immune_to: list[str] = []                  # ×0

    model_config = {"from_attributes": True}
