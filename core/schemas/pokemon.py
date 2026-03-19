"""Pydantic schemas for Pokemon API responses."""

from typing import Optional

from pydantic import BaseModel


class PokemonStatSchema(BaseModel):
    hp: int
    attack: int
    defense: int
    sp_attack: int
    sp_defense: int
    speed: int

    model_config = {"from_attributes": True}


class PokemonTypeSchema(BaseModel):
    slot: int
    type_name: str

    model_config = {"from_attributes": True}


class PokemonMoveSchema(BaseModel):
    move_name: str
    move_type: str
    power: Optional[int] = None
    accuracy: Optional[int] = None
    category: str
    learn_method: str
    learn_level: Optional[int] = None

    model_config = {"from_attributes": True}


class PokemonSummarySchema(BaseModel):
    id: int
    name: str
    pokedex_number: int
    types: list[str]
    sprite_url: Optional[str] = None
    form_name: Optional[str] = None

    model_config = {"from_attributes": True}


class EvolutionConditionSchema(BaseModel):
    trigger: str
    min_level: Optional[int] = None
    item_name: Optional[str] = None
    item_name_fr: Optional[str] = None
    to_pokemon_id: int
    to_pokedex_number: int
    to_name: str
    to_sprite_url: Optional[str] = None
    is_alternate_form: bool = False

    model_config = {"from_attributes": True}


class PreEvolutionSchema(BaseModel):
    trigger: str
    min_level: Optional[int] = None
    item_name: Optional[str] = None
    item_name_fr: Optional[str] = None
    from_pokemon_id: int
    from_pokedex_number: int
    from_name: str
    from_sprite_url: Optional[str] = None
    is_alternate_form: bool = False

    model_config = {"from_attributes": True}


class TypeMatchupSchema(BaseModel):
    type_name: str
    multiplier: float


class PokemonDetailSchema(BaseModel):
    id: int
    name: str
    pokedex_number: int
    form: str
    types: list[str]
    stats: PokemonStatSchema
    height_m: float
    weight_kg: float
    sprite_url: Optional[str] = None
    description: Optional[str] = None
    audio_url: Optional[str] = None
    weaknesses: list[TypeMatchupSchema] = []
    resistances: list[TypeMatchupSchema] = []
    immunities: list[str] = []
    moves: list[PokemonMoveSchema] = []
    pre_evolutions: list[PreEvolutionSchema] = []
    evolutions: list[EvolutionConditionSchema] = []

    model_config = {"from_attributes": True}
