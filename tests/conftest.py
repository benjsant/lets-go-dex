"""Shared test fixtures for Let's Go Dex."""

import os

# Disable API key auth for tests
os.environ["API_KEY_REQUIRED"] = "false"

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from core.db.base import Base
from core.models import (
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


@pytest.fixture(scope="session")
def test_engine():
    """Create an in-memory SQLite engine for tests."""
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    yield engine
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def db_session(test_engine):
    """Create a fresh DB session for each test."""
    Session = sessionmaker(bind=test_engine)
    session = Session()
    yield session
    session.rollback()
    session.close()


@pytest.fixture
def api_client():
    """Create a FastAPI test client."""
    from fastapi.testclient import TestClient

    from api.main import app

    with TestClient(app) as client:
        yield client


@pytest.fixture
def seeded_db(test_engine):
    """Seed the database with test data and return a session factory.

    Inserts types, forms, learn methods, species, pokemon, stats, moves,
    type effectiveness, pokemon_move, and descriptions.
    """
    Session = sessionmaker(bind=test_engine)
    session = Session()

    # Clean all tables first
    for table in reversed(Base.metadata.sorted_tables):
        session.execute(table.delete())
    session.commit()

    # Forms
    form_base = Form(id=1, name="base")
    form_alola = Form(id=2, name="alola")
    form_mega = Form(id=3, name="mega")
    session.add_all([form_base, form_alola, form_mega])
    session.flush()

    # Types
    type_feu = Type(id=1, name="Feu")
    type_eau = Type(id=2, name="Eau")
    type_plante = Type(id=3, name="Plante")
    type_normal = Type(id=4, name="Normal")
    session.add_all([type_feu, type_eau, type_plante, type_normal])
    session.flush()

    # Type effectiveness
    rules = [
        TypeEffectiveness(attacking_type_id=1, defending_type_id=3, multiplier=2.0),   # Feu > Plante
        TypeEffectiveness(attacking_type_id=1, defending_type_id=2, multiplier=0.5),   # Feu < Eau
        TypeEffectiveness(attacking_type_id=2, defending_type_id=1, multiplier=2.0),   # Eau > Feu
        TypeEffectiveness(attacking_type_id=3, defending_type_id=2, multiplier=2.0),   # Plante > Eau
        TypeEffectiveness(attacking_type_id=2, defending_type_id=3, multiplier=0.5),   # Eau < Plante
        TypeEffectiveness(attacking_type_id=3, defending_type_id=1, multiplier=0.5),   # Plante < Feu
    ]
    session.add_all(rules)
    session.flush()

    # Learn methods
    lm_level = LearnMethod(id=1, name="level_up")
    lm_ct = LearnMethod(id=2, name="ct")
    session.add_all([lm_level, lm_ct])
    session.flush()

    # Move categories
    cat_physique = MoveCategory(id=1, name="Physique")
    cat_speciale = MoveCategory(id=2, name="Spéciale")
    session.add_all([cat_physique, cat_speciale])
    session.flush()

    # Moves
    move_flammeche = Move(
        id=1, name="Flammèche", power=40, accuracy=100,
        description="Attaque de feu basique.", category_id=2,
        damage_type="offensif", priority=0, type_id=1,
    )
    move_pistolet = Move(
        id=2, name="Pistolet à O", power=40, accuracy=100,
        description="Attaque d'eau basique.", category_id=2,
        damage_type="offensif", priority=0, type_id=2,
    )
    session.add_all([move_flammeche, move_pistolet])
    session.flush()

    # Species
    species_salameche = PokemonSpecies(id=1, pokedex_number=4, name_fr="Salamèche", name_en="Charmander")
    species_carapuce = PokemonSpecies(id=2, pokedex_number=7, name_fr="Carapuce", name_en="Squirtle")
    session.add_all([species_salameche, species_carapuce])
    session.flush()

    # Pokemon
    pokemon_salameche = Pokemon(
        id=1, species_id=1, name_pokeapi="charmander",
        name_pokepedia="Salamèche", form_id=1,
        height_m=0.6, weight_kg=8.5,
        sprite_url="https://raw.githubusercontent.com/sprites/4.png",
    )
    pokemon_carapuce = Pokemon(
        id=2, species_id=2, name_pokeapi="squirtle",
        name_pokepedia="Carapuce", form_id=1,
        height_m=0.5, weight_kg=9.0,
        sprite_url="https://raw.githubusercontent.com/sprites/7.png",
    )
    session.add_all([pokemon_salameche, pokemon_carapuce])
    session.flush()

    # Stats
    stat_salameche = PokemonStat(
        pokemon_id=1, hp=39, attack=52, defense=43,
        sp_attack=60, sp_defense=50, speed=65,
    )
    stat_carapuce = PokemonStat(
        pokemon_id=2, hp=44, attack=48, defense=65,
        sp_attack=50, sp_defense=64, speed=43,
    )
    session.add_all([stat_salameche, stat_carapuce])
    session.flush()

    # Pokemon types
    session.add_all([
        PokemonType(pokemon_id=1, type_id=1, slot=1),  # Salamèche = Feu
        PokemonType(pokemon_id=2, type_id=2, slot=1),  # Carapuce = Eau
    ])
    session.flush()

    # Pokemon moves
    session.add_all([
        PokemonMove(id=1, pokemon_id=1, move_id=1, learn_method_id=1, learn_level=7),   # Salamèche apprend Flammèche
        PokemonMove(id=2, pokemon_id=2, move_id=2, learn_method_id=1, learn_level=7),   # Carapuce apprend Pistolet à O
        PokemonMove(id=3, pokemon_id=2, move_id=1, learn_method_id=2, learn_level=None),  # Carapuce apprend Flammèche par CT
    ])
    session.flush()

    # Descriptions
    session.add_all([
        PokemonDescription(id=1, pokemon_id=1, language="fr", text="Il préfère les choses chaudes."),
        PokemonDescription(id=2, pokemon_id=2, language="fr", text="Il se cache dans sa carapace."),
    ])
    session.flush()

    session.commit()

    yield session

    session.rollback()
    session.close()


@pytest.fixture
def seeded_client(seeded_db):
    """FastAPI test client with seeded database."""
    from fastapi.testclient import TestClient

    from api.main import app
    from core.db.session import get_db

    def _override_db():
        try:
            yield seeded_db
        finally:
            pass

    app.dependency_overrides[get_db] = _override_db

    with TestClient(app) as client:
        yield client

    app.dependency_overrides.clear()
