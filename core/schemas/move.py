"""Pydantic schemas for Move API responses."""

from typing import Optional

from pydantic import BaseModel


class MoveCategorySchema(BaseModel):
    id: int
    name: str

    model_config = {"from_attributes": True}


class MoveSummarySchema(BaseModel):
    id: int
    name: str
    power: Optional[int] = None
    accuracy: Optional[int] = None
    type: str
    category: str
    priority: int

    model_config = {"from_attributes": True}


class MovePokemonSchema(BaseModel):
    """A Pokémon that can learn a given move."""

    pokemon_id: int
    pokemon_name: str
    pokedex_number: int
    sprite_url: Optional[str] = None
    form_name: Optional[str] = None
    learn_method: str
    learn_level: Optional[int] = None

    model_config = {"from_attributes": True}


class MoveDetailSchema(MoveSummarySchema):
    description: Optional[str] = None
    damage_type: Optional[str] = None
    pokemon_learners: list[MovePokemonSchema] = []

    model_config = {"from_attributes": True}
