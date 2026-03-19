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
