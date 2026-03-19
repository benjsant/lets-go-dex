"""Phase 3: Enrich Pokemon data from PokeAPI.

Fetches stats, sprites, height, weight for each Pokemon form.
Idempotent and re-runnable. Threaded for I/O-bound API calls.
"""

from __future__ import annotations

import logging
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from decimal import Decimal
from typing import Optional

import requests
from sqlalchemy.orm import Session

from core.db.guards.evolution_condition import upsert_evolution_condition
from core.db.guards.pokemon_stats import upsert_pokemon_stats
from core.db.session import SessionLocal
from core.models import Form, Pokemon, PokemonSpecies

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
LOGGER = logging.getLogger(__name__)

MAX_WORKERS = 10
REQUEST_DELAY = 0.05
REQUEST_TIMEOUT = 10
RETRY_DELAY = 2
MAX_RETRIES = 3

POKEAPI_URL = "https://pokeapi.co/api/v2/pokemon/{}"

# Sprite overrides for starter forms (use standard sprite)
BASE_SPRITES = {
    "pikachu-starter": (
        "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/25.png"
    ),
    "eevee-starter": (
        "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/133.png"
    ),
}


def _get_pokemon_data(name: str) -> Optional[dict]:
    """Retrieve and normalize Pokemon data from PokeAPI with retries."""
    url = POKEAPI_URL.format(name.lower())
    for _ in range(MAX_RETRIES):
        try:
            response = requests.get(url, timeout=REQUEST_TIMEOUT)
            if response.status_code == 200:
                payload = response.json()
                stats = {
                    stat["stat"]["name"]: stat["base_stat"]
                    for stat in payload["stats"]
                }
                time.sleep(REQUEST_DELAY)
                return {
                    "hp": stats.get("hp"),
                    "attack": stats.get("attack"),
                    "defense": stats.get("defense"),
                    "sp_attack": stats.get("special-attack"),
                    "sp_defense": stats.get("special-defense"),
                    "speed": stats.get("speed"),
                    "height_m": Decimal(payload["height"]) / 10,
                    "weight_kg": Decimal(payload["weight"]) / 10,
                    "sprite_url": (payload.get("sprites") or {}).get("front_default"),
                }
            LOGGER.warning("%s: HTTP %s", name, response.status_code)
        except (requests.RequestException, KeyError, ValueError) as exc:
            LOGGER.warning("%s: request failed (%s)", name, exc)
        time.sleep(RETRY_DELAY)
    return None


def _process_pokemon(pokemon_id: int, starter_form_id: int) -> Optional[str]:
    """Enrich a single Pokemon record using PokeAPI data."""
    session: Session = SessionLocal()
    try:
        pokemon = session.get(Pokemon, pokemon_id)
        if pokemon is None or not pokemon.name_pokeapi:
            return None

        # Skip if already enriched (stats exist and dimensions are set)
        if pokemon.stats is not None and float(pokemon.height_m) > 0:
            return None

        data = _get_pokemon_data(pokemon.name_pokeapi)
        if data is None:
            LOGGER.error("Failed to retrieve %s", pokemon.name_pokeapi)
            return None

        pokemon.height_m = data["height_m"]
        pokemon.weight_kg = data["weight_kg"]

        if pokemon.form_id == starter_form_id:
            sprite_key = pokemon.name_pokeapi.lower()
            pokemon.sprite_url = BASE_SPRITES.get(sprite_key, data["sprite_url"])
        else:
            pokemon.sprite_url = data["sprite_url"]

        upsert_pokemon_stats(
            session=session,
            pokemon_id=pokemon.id,
            hp=data["hp"],
            attack=data["attack"],
            defense=data["defense"],
            sp_attack=data["sp_attack"],
            sp_defense=data["sp_defense"],
            speed=data["speed"],
        )

        session.commit()
        LOGGER.info(" %s enriched", pokemon.name_pokeapi)
        return pokemon.name_pokeapi

    except Exception as exc:
        session.rollback()
        LOGGER.error(" Error processing Pokemon %s: %s", pokemon_id, exc)
        return None
    finally:
        session.close()


def run():
    """Enrich all Pokemon records from PokeAPI."""
    session: Session = SessionLocal()
    try:
        pokemon_ids = [row.id for row in session.query(Pokemon.id).all()]
        starter_form_id = (
            session.query(Form.id).filter_by(name="starter").scalar()
        )
        if starter_form_id is None:
            raise RuntimeError("Starter form not found in database")
    finally:
        session.close()

    LOGGER.info("  %d Pokemon to enrich via PokeAPI", len(pokemon_ids))

    updated = 0
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futures = (
            executor.submit(_process_pokemon, pid, starter_form_id)
            for pid in pokemon_ids
        )
        for future in as_completed(futures):
            if future.result() is not None:
                updated += 1

    print(f"  PokeAPI enrichment completed: {updated} Pokemon enriched")

    _load_evolution_conditions()


# ---------------------------------------------------------------------------
# Evolution conditions
# ---------------------------------------------------------------------------

POKEAPI_SPECIES_URL = "https://pokeapi.co/api/v2/pokemon-species/{}"
POKEAPI_ITEM_URL = "https://pokeapi.co/api/v2/item/{}"

# Triggers valid in LGPE — others are skipped entirely
# friendship is kept but flagged (rare in LGPE, may differ for Alola forms)
LGPE_TRIGGER_MAP = {
    "level-up": "level_up",
    "use-item": "use_item",
    "trade":    "trade",
    "shed":     "level_up",   # Shedinja: appears at level-up with empty slot
    # friendship kept informational — Alolan Persian is level 28 in LGPE, not friendship
    # but we store it with a note rather than silently drop it
    "friendship": "friendship",
}

# Triggers that do not exist in LGPE and should be silently ignored
_LGPE_SKIP_TRIGGERS = {
    "spin", "tower-of-darkness", "tower-of-waters", "three-critical-hits",
    "take-damage", "agile-style-move", "strong-style-move", "recoil-damage", "other",
}


def _fetch_json(url: str) -> Optional[dict]:
    """Fetch JSON from PokeAPI with retries."""
    for _ in range(MAX_RETRIES):
        try:
            response = requests.get(url, timeout=REQUEST_TIMEOUT)
            if response.status_code == 200:
                time.sleep(REQUEST_DELAY)
                return response.json()
            if response.status_code == 404:
                return None
            LOGGER.warning("HTTP %s for %s", response.status_code, url)
        except requests.RequestException as exc:
            LOGGER.warning("Request failed for %s: %s", url, exc)
        time.sleep(RETRY_DELAY)
    return None


def _get_item_name_fr(item_slug: str) -> str:
    """Fetch French item name from PokeAPI."""
    data = _fetch_json(POKEAPI_ITEM_URL.format(item_slug))
    if not data:
        return item_slug
    for entry in data.get("names", []):
        if entry["language"]["name"] == "fr":
            return entry["name"]
    # Fallback to English
    for entry in data.get("names", []):
        if entry["language"]["name"] == "en":
            return entry["name"]
    return item_slug


def _walk_chain(chain: dict, conditions: list, species_name_to_id: dict) -> None:
    """Recursively walk an evolution chain and collect evolution conditions."""
    from_name = chain["species"]["name"]
    from_id = species_name_to_id.get(from_name)

    for node in chain.get("evolves_to", []):
        to_name = node["species"]["name"]
        to_id = species_name_to_id.get(to_name)

        if from_id and to_id:
            for detail in node.get("evolution_details", []):
                trigger_raw = detail.get("trigger", {}).get("name", "other")
                if trigger_raw in _LGPE_SKIP_TRIGGERS:
                    continue
                trigger = LGPE_TRIGGER_MAP.get(trigger_raw)
                if trigger is None:
                    continue
                item = detail.get("item")
                conditions.append({
                    "from_species_id": from_id,
                    "to_species_id": to_id,
                    "trigger": trigger,
                    "min_level": detail.get("min_level"),
                    "item_slug": item["name"] if item else None,
                })

        _walk_chain(node, conditions, species_name_to_id)


def _load_evolution_conditions() -> None:
    """Fetch and store evolution conditions for all species in the DB."""
    session: Session = SessionLocal()
    try:
        # Build name_pokeapi → species_id map (using base form only to get species names)
        rows = (
            session.query(PokemonSpecies.id, PokemonSpecies.name_en)
            .all()
        )
        # PokeAPI uses English lowercased names
        species_name_to_id = {
            row.name_en.lower().replace(" ", "-"): row.id
            for row in rows
            if row.name_en
        }
        all_species_names = list(species_name_to_id.keys())
    finally:
        session.close()

    # Fetch all evolution chains (deduplicated — one chain covers multiple species)
    seen_chain_urls: set[str] = set()
    all_conditions: list[dict] = []

    for species_name in all_species_names:
        species_data = _fetch_json(POKEAPI_SPECIES_URL.format(species_name))
        if not species_data:
            continue
        chain_url = (species_data.get("evolution_chain") or {}).get("url")
        if not chain_url or chain_url in seen_chain_urls:
            continue
        seen_chain_urls.add(chain_url)

        chain_data = _fetch_json(chain_url)
        if not chain_data:
            continue

        _walk_chain(chain_data["chain"], all_conditions, species_name_to_id)

    # Deduplicate by (from_species_id, to_species_id) — keep first occurrence
    seen_pairs: set[tuple[int, int]] = set()
    unique_conditions: list[dict] = []
    for cond in all_conditions:
        pair = (cond["from_species_id"], cond["to_species_id"])
        if pair not in seen_pairs:
            seen_pairs.add(pair)
            unique_conditions.append(cond)

    # Resolve French item names (cached to avoid duplicate calls)
    item_fr_cache: dict[str, str] = {}
    inserted = 0

    session = SessionLocal()
    try:
        for cond in unique_conditions:
            item_slug = cond["item_slug"]
            if item_slug and item_slug not in item_fr_cache:
                item_fr_cache[item_slug] = _get_item_name_fr(item_slug)

            _, created = upsert_evolution_condition(
                session,
                from_species_id=cond["from_species_id"],
                to_species_id=cond["to_species_id"],
                trigger=cond["trigger"],
                min_level=cond["min_level"],
                item_name=item_slug,
                item_name_fr=item_fr_cache.get(item_slug) if item_slug else None,
            )
            if created:
                inserted += 1

        session.commit()
        LOGGER.info("  Evolution conditions: %d inserted", inserted)
    except Exception as exc:
        session.rollback()
        LOGGER.error("  Error inserting evolution conditions: %s", exc)
        raise
    finally:
        session.close()

    print(f"  Evolution conditions loaded: {inserted} entries")
