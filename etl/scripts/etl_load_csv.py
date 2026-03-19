"""Phase 2: Load CSV reference data into PostgreSQL.

CSV files loaded:
    - liste_pokemon.csv (188 Pokemon)
    - liste_capacite_lets_go.csv (226 moves)
    - table_type.csv (324 type effectiveness rules)
"""

from __future__ import annotations

import csv
from decimal import Decimal
from pathlib import Path

import core.models  # noqa: F401 — ensure all models are registered

from core.db.guards.move import upsert_move
from core.db.guards.pokemon import upsert_pokemon
from core.db.guards.pokemon_species import upsert_pokemon_species
from core.db.guards.pokemon_type import upsert_pokemon_type
from core.db.guards.type import upsert_type
from core.db.session import SessionLocal
from core.models import Form, MoveCategory, TypeEffectiveness
from etl.utils.constants import get_priority_from_damage_type
from etl.utils.normalizers import normalize_bool, normalize_int, normalize_key

CSV_DIR = Path(__file__).resolve().parent.parent / "data" / "csv"


def run():
    """Load all CSV reference data."""
    db = SessionLocal()
    try:
        _load_forms(db)
        _load_learn_methods(db)
        _load_move_categories(db)
        _load_types(db)
        _load_pokemon_species(db)
        _load_pokemon(db)
        _load_pokemon_types(db)
        _load_moves(db)
        _load_type_effectiveness(db)
        db.commit()
        print("  All CSV data loaded successfully")
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def _load_forms(db):
    """Load Pokemon form types."""
    forms = ["base", "alola", "mega", "mega_x", "mega_y", "starter"]
    for name in forms:
        if not db.query(Form).filter_by(name=name).first():
            db.add(Form(name=name))
    db.flush()
    print(f"  Forms: {len(forms)}")


def _load_learn_methods(db):
    """Load move learning methods."""
    from core.models import LearnMethod
    methods = [
        "level_up", "ct", "move_tutor",
        "starter_exclusive", "mega_exclusive",
        "evolution", "before_evolution",
    ]
    for name in methods:
        if not db.query(LearnMethod).filter_by(name=name).first():
            db.add(LearnMethod(name=name))
    db.flush()
    print(f"  Learn methods: {len(methods)}")


def _load_move_categories(db):
    """Load move categories."""
    categories = ["Physique", "Spéciale", "Statut"]
    for name in categories:
        if not db.query(MoveCategory).filter_by(name=name).first():
            db.add(MoveCategory(name=name))
    db.flush()
    print(f"  Move categories: {len(categories)}")


def _load_types(db):
    """Load elemental types from Pokemon CSV (type_1 and type_2 columns)."""
    seen: set[str] = set()
    with open(CSV_DIR / "liste_pokemon.csv", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            for col in ("type_1", "type_2"):
                name = row.get(col)
                if not name:
                    continue
                key = normalize_key(name)
                if key in seen:
                    continue
                upsert_type(db, name=name.strip())
                seen.add(key)
    db.flush()
    print(f"  Types: {len(seen)}")


def _load_pokemon_species(db):
    """Load Pokemon species from CSV."""
    count = 0
    with open(CSV_DIR / "liste_pokemon.csv", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            upsert_pokemon_species(
                db,
                id=int(row["id"]),
                pokedex_number=int(row["num_pokedex"]),
                name_fr=row["nom_fr"].strip(),
                name_en=row.get("nom_eng", "").strip() or None,
            )
            count += 1
    db.flush()
    print(f"  Pokemon species: {count}")


def _detect_form_name(row: dict) -> str:
    """Determine form name from CSV row flags and nom_pokeapi."""
    if normalize_bool(row.get("mega")):
        name_pokeapi = (row.get("nom_pokeapi") or "").lower()
        if name_pokeapi.endswith("-mega-x"):
            return "mega_x"
        if name_pokeapi.endswith("-mega-y"):
            return "mega_y"
        return "mega"
    if normalize_bool(row.get("alola")):
        return "alola"
    if normalize_bool(row.get("starter")):
        return "starter"
    return "base"


def _load_pokemon(db):
    """Load Pokemon forms and associate them with species."""
    form_map = {form.name: form.id for form in db.query(Form).all()}
    count = 0
    with open(CSV_DIR / "liste_pokemon.csv", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            species_id = int(row["id"])
            form_name = _detect_form_name(row)
            form_id = form_map.get(form_name)
            if not form_id:
                raise ValueError(f"Form '{form_name}' not found in DB")
            upsert_pokemon(
                db,
                species_id=species_id,
                form_id=form_id,
                name_pokeapi=row.get("nom_pokeapi", "").strip(),
                name_pokepedia=row.get("nom_pokepedia", "").strip(),
                height_m=Decimal("0.00"),
                weight_kg=Decimal("0.00"),
                sprite_url=None,
            )
            count += 1
    db.flush()
    print(f"  Pokemon forms: {count}")


def _load_pokemon_types(db):
    """Associate Pokemon forms with their elemental types."""
    from core.models import Pokemon, Type
    type_map = {normalize_key(t.name): t.id for t in db.query(Type).all()}
    with open(CSV_DIR / "liste_pokemon.csv", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            species_id = int(row["id"])
            form_name = _detect_form_name(row)
            pokemon = (
                db.query(Pokemon)
                .join(Form)
                .filter(Pokemon.species_id == species_id, Form.name == form_name)
                .one_or_none()
            )
            if not pokemon:
                continue
            if row.get("type_1"):
                upsert_pokemon_type(
                    db,
                    pokemon_id=pokemon.id,
                    type_id=type_map[normalize_key(row["type_1"])],
                    slot=1,
                )
            if row.get("type_2"):
                upsert_pokemon_type(
                    db,
                    pokemon_id=pokemon.id,
                    type_id=type_map[normalize_key(row["type_2"])],
                    slot=2,
                )
    db.flush()
    print("  Pokemon types: assigned")


def _load_moves(db):
    """Load moves from CSV with type, category, power, accuracy, and priority."""
    from core.models import Type
    type_map = {normalize_key(t.name): t.id for t in db.query(Type).all()}
    category_map = {normalize_key(c.name): c.id for c in db.query(MoveCategory).all()}

    # Normalize category keys: CSV uses 'physique'/'spécial'/'autre'
    # DB uses 'Physique'/'Spéciale'/'Statut' — map CSV values
    csv_category_map = {
        "physique": normalize_key("Physique"),
        "spécial": normalize_key("Spéciale"),
        "special": normalize_key("Spéciale"),
        "autre": normalize_key("Statut"),
        "statut": normalize_key("Statut"),
    }

    count = 0
    with open(CSV_DIR / "liste_capacite_lets_go.csv", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            type_key = normalize_key(row["type"])
            type_id = type_map.get(type_key)
            if not type_id:
                print(f"  [WARN] Unknown type '{row['type']}' for move '{row['nom_français']}'")
                continue

            raw_category = normalize_key(row["classe"])
            category_key = csv_category_map.get(raw_category, raw_category)
            category_id = category_map.get(category_key)
            if not category_id:
                print(f"  [WARN] Unknown category '{row['classe']}' for move '{row['nom_français']}'")
                continue

            damage_type = row.get("type_degats") or None
            priority = get_priority_from_damage_type(damage_type)

            upsert_move(
                db,
                name=row["nom_français"].strip(),
                type_id=type_id,
                category_id=category_id,
                power=normalize_int(row.get("puissance")),
                accuracy=normalize_int(row.get("précision")),
                description=row.get("description", "").strip() or None,
                damage_type=damage_type,
                priority=priority,
            )
            count += 1
    db.flush()
    print(f"  Moves: {count}")


def _load_type_effectiveness(db):
    """Load type effectiveness matrix from table_type.csv."""
    from core.models import Type
    type_map = {normalize_key(t.name): t.id for t in db.query(Type).all()}

    count = 0
    with open(CSV_DIR / "table_type.csv", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            atk_key = normalize_key(row["type_attaquant"])
            def_key = normalize_key(row["type_defenseur"])
            atk_id = type_map.get(atk_key)
            def_id = type_map.get(def_key)
            if not atk_id or not def_id:
                print(f"  [WARN] Unknown type in effectiveness: {row['type_attaquant']} vs {row['type_defenseur']}")
                continue
            effectiveness = TypeEffectiveness(
                attacking_type_id=atk_id,
                defending_type_id=def_id,
                multiplier=Decimal(row["multiplicateur"]),
            )
            db.merge(effectiveness)
            count += 1
    db.flush()
    print(f"  Type effectiveness: {count} rules")
