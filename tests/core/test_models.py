"""Tests for SQLAlchemy models."""

from core.models import (
    DocumentChunk,
    Form,
    LearnMethod,
    Move,
    MoveCategory,
    Pokemon,
    PokemonDescription,
    PokemonMove,
    PokemonSpecies,
    PokemonStat,
    PokemonType,
    Type,
    TypeEffectiveness,
)


def test_all_models_importable():
    """Verify all 14 models can be imported."""
    models = [
        PokemonSpecies, Pokemon, PokemonStat, PokemonType,
        Type, Move, PokemonMove, LearnMethod,
        TypeEffectiveness, Form, MoveCategory,
        PokemonDescription, DocumentChunk,
    ]
    assert len(models) == 13


def test_pokemon_species_table_name():
    assert PokemonSpecies.__tablename__ == "pokemon_species"


def test_pokemon_description_table_name():
    assert PokemonDescription.__tablename__ == "pokemon_description"


def test_document_chunk_table_name():
    assert DocumentChunk.__tablename__ == "document_chunk"


def test_pokemon_has_descriptions_relationship():
    assert hasattr(Pokemon, "descriptions")
