"""Tests for Pokemon description generation."""

from unittest.mock import MagicMock


def test_build_description_basic():
    """Description builder should produce French text."""
    from etl.scripts.etl_descriptions import build_description

    pokemon = MagicMock()
    pokemon.species.name_fr = "Dracaufeu"
    pokemon.height_m = 1.7
    pokemon.weight_kg = 90.5
    pokemon.moves = []

    type1 = MagicMock()
    type1.type.name = "Feu"
    type1.slot = 1
    type2 = MagicMock()
    type2.type.name = "Vol"
    type2.slot = 2
    pokemon.types = [type1, type2]

    stats = MagicMock()
    stats.hp = 78
    stats.attack = 84
    stats.defense = 78
    stats.sp_attack = 109
    stats.sp_defense = 85
    stats.speed = 100
    pokemon.stats = stats

    desc = build_description(pokemon)
    assert "Dracaufeu" in desc
    assert "Feu" in desc
    assert "Vol" in desc
    assert "534" in desc  # total stats
    assert "Attaque Spéciale" in desc  # best stat
