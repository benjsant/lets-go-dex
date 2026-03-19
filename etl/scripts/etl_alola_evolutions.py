"""Alola evolution conditions for Let's Go Pikachu/Eevee.

Inserts the correct evolution conditions for Alola forms.
PokeAPI does not return Alola-specific evolution chains, so these
are hardcoded from in-game data.

Idempotent: uses upsert, safe to re-run.
"""

from __future__ import annotations

import logging

from sqlalchemy.orm import Session

from core.db.guards.evolution_condition import upsert_evolution_condition
from core.db.session import SessionLocal

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
LOGGER = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Alola evolution conditions (LGPE)
# ---------------------------------------------------------------------------
# fmt: off
ALOLA_EVOLUTIONS: list[dict] = [
    # Rattata d'Alola → Rattatac d'Alola
    {"from_species_id": 169, "to_species_id": 170, "trigger": "level_up",
     "min_level": 20, "item_name": None, "item_name_fr": None},
    # Pikachu (Kanto, species 25) → Raichu d'Alola
    {"from_species_id": 25,  "to_species_id": 171, "trigger": "use_item",
     "min_level": None, "item_name": "thunder-stone", "item_name_fr": "Pierre Foudre"},
    # Sabelette d'Alola → Sablaireau d'Alola
    {"from_species_id": 172, "to_species_id": 173, "trigger": "use_item",
     "min_level": None, "item_name": "ice-stone", "item_name_fr": "Pierre Glace"},
    # Goupix d'Alola → Feunard d'Alola
    {"from_species_id": 174, "to_species_id": 175, "trigger": "use_item",
     "min_level": None, "item_name": "ice-stone", "item_name_fr": "Pierre Glace"},
    # Taupiqueur d'Alola → Triopikeur d'Alola
    {"from_species_id": 176, "to_species_id": 177, "trigger": "level_up",
     "min_level": 26, "item_name": None, "item_name_fr": None},
    # Miaouss d'Alola → Persian d'Alola (friendship in LGPE)
    {"from_species_id": 178, "to_species_id": 179, "trigger": "friendship",
     "min_level": None, "item_name": None, "item_name_fr": None},
    # Racaillou d'Alola → Gravalanch d'Alola
    {"from_species_id": 180, "to_species_id": 181, "trigger": "level_up",
     "min_level": 25, "item_name": None, "item_name_fr": None},
    # Gravalanch d'Alola → Grolem d'Alola
    {"from_species_id": 181, "to_species_id": 182, "trigger": "trade",
     "min_level": None, "item_name": None, "item_name_fr": None},
    # Tadmorv d'Alola → Grotadmorv d'Alola
    {"from_species_id": 183, "to_species_id": 184, "trigger": "level_up",
     "min_level": 38, "item_name": None, "item_name_fr": None},
    # Noeunoeuf (Kanto, species 102) → Noadkoko d'Alola
    {"from_species_id": 102, "to_species_id": 185, "trigger": "use_item",
     "min_level": None, "item_name": "leaf-stone", "item_name_fr": "Pierre Plante"},
    # Osselait (Kanto, species 104) → Ossatueur d'Alola
    {"from_species_id": 104, "to_species_id": 186, "trigger": "level_up",
     "min_level": 28, "item_name": None, "item_name_fr": None},
]
# fmt: on


def run() -> None:
    """Insert/update Alola evolution conditions."""
    session: Session = SessionLocal()
    inserted = 0
    updated = 0

    try:
        for cond in ALOLA_EVOLUTIONS:
            _, created = upsert_evolution_condition(
                session,
                from_species_id=cond["from_species_id"],
                to_species_id=cond["to_species_id"],
                trigger=cond["trigger"],
                min_level=cond["min_level"],
                item_name=cond["item_name"],
                item_name_fr=cond["item_name_fr"],
            )
            if created:
                inserted += 1
            else:
                updated += 1

        session.commit()
        LOGGER.info(
            "  Alola evolution conditions: %d inserted, %d updated",
            inserted,
            updated,
        )
    except Exception as exc:
        session.rollback()
        LOGGER.error("  Error inserting Alola evolution conditions: %s", exc)
        raise
    finally:
        session.close()

    print(
        f"  Alola evolution conditions loaded: {inserted} inserted, {updated} updated"
    )
