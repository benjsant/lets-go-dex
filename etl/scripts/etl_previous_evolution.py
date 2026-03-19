"""Phase 5: Inherit moves from previous evolutions.

Copies move learnsets from pre-evolution Pokemon to their evolutions.
- Processes Base, Alola, and Starter forms (excludes Mega forms)
- Uses PokeAPI evolution chain to find previous evolutions
- Idempotent: only inserts missing moves
- learn_level is set to -2 for inherited moves
- learn_method is 'before_evolution'
"""

from __future__ import annotations

import logging
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Dict, List, Optional

import requests
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from sqlalchemy.orm import joinedload

from core.db.session import SessionLocal
from core.models import Form, LearnMethod, Move, Pokemon, PokemonMove

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
LOGGER = logging.getLogger(__name__)

POKEAPI_SPECIES_URL = "https://pokeapi.co/api/v2/pokemon-species/{}"
REQUEST_DELAY = 0.05
REQUEST_TIMEOUT = 10
RETRY_DELAY = 2
MAX_RETRIES = 3
MAX_WORKERS = 10

INCLUDED_FORM_NAMES = ["base", "alola", "starter"]


def _get_species_data(name_or_id: str) -> Optional[dict]:
    """Retrieve Pokemon species data from PokeAPI with retries."""
    for _ in range(MAX_RETRIES):
        try:
            response = requests.get(
                POKEAPI_SPECIES_URL.format(name_or_id),
                timeout=REQUEST_TIMEOUT,
            )
            if response.status_code == 200:
                time.sleep(REQUEST_DELAY)
                return response.json()
            LOGGER.warning("HTTP %s while fetching species %s", response.status_code, name_or_id)
        except requests.RequestException as exc:
            LOGGER.warning("Request failed for species %s: %s", name_or_id, exc)
        time.sleep(RETRY_DELAY)
    return None


def _walk_chain_for_previous(chain: dict, target_name: str, previous_names: List[str]) -> bool:
    """Walk evolution chain to collect previous evolution names."""
    if chain["species"]["name"] == target_name:
        return True
    for evolution in chain.get("evolves_to", []):
        if _walk_chain_for_previous(evolution, target_name, previous_names):
            previous_names.append(chain["species"]["name"])
            return True
    return False


def _process_pokemon_moves(
    pokemon_id: int,
    name_pokeapi: str,
    form_id: int,
    move_cache: Dict[str, int],
    before_evo_lm_id: int,
    alola_form_id: int,
    starter_form_id: int,
) -> int:
    """Thread worker to inherit moves from previous evolutions."""
    session: Session = SessionLocal()
    inherited_count = 0

    try:
        pokemon = (
            session.query(Pokemon)
            .options(joinedload(Pokemon.moves).joinedload(PokemonMove.move))
            .filter(Pokemon.id == pokemon_id)
            .first()
        )
        if pokemon is None or not name_pokeapi:
            return 0

        existing_moves = {pm.move.name.lower() for pm in pokemon.moves}

        # Normalize species name for PokeAPI (strip form suffix)
        species_name = name_pokeapi.replace("-alola", "").replace("-starter", "")

        species_data = _get_species_data(species_name)
        if not species_data or not species_data.get("evolution_chain"):
            return 0

        try:
            response = requests.get(
                species_data["evolution_chain"]["url"],
                timeout=REQUEST_TIMEOUT,
            )
            response.raise_for_status()
            chain_data = response.json()["chain"]
        except requests.RequestException as exc:
            LOGGER.warning("Cannot fetch evolution chain for %s: %s", species_name, exc)
            return 0

        previous_names: List[str] = []
        _walk_chain_for_previous(chain_data, species_name, previous_names)

        if not previous_names:
            return 0

        for prev_name in previous_names:
            candidates = [prev_name]
            if form_id == alola_form_id:
                candidates.append(f"{prev_name}-alola")
            elif form_id == starter_form_id:
                candidates.append(f"{prev_name}-starter")

            for candidate_name in candidates:
                base_pokemon = (
                    session.query(Pokemon)
                    .options(joinedload(Pokemon.moves).joinedload(PokemonMove.move))
                    .filter(Pokemon.name_pokeapi == candidate_name)
                    .first()
                )
                if base_pokemon is None:
                    continue

                for pokemon_move in base_pokemon.moves:
                    move_name = pokemon_move.move.name.lower()
                    if move_name in existing_moves:
                        continue
                    move_id = move_cache.get(move_name)
                    if move_id is None:
                        continue

                    stmt = (
                        insert(PokemonMove)
                        .values(
                            pokemon_id=pokemon.id,
                            move_id=move_id,
                            learn_method_id=before_evo_lm_id,
                            learn_level=-2,
                        )
                        .on_conflict_do_nothing(
                            index_elements=["pokemon_id", "move_id", "learn_method_id"],
                        )
                    )
                    session.execute(stmt)
                    inherited_count += 1
                    existing_moves.add(move_name)

        session.commit()
        if inherited_count:
            LOGGER.info(" %s inherited %d moves from previous evolutions", name_pokeapi, inherited_count)
        return inherited_count

    except Exception as exc:
        session.rollback()
        LOGGER.error(" Error for %s: %s", name_pokeapi, exc)
        return 0
    finally:
        session.close()


def run():
    """Copy moves from pre-evolution Pokemon to their evolutions."""
    session: Session = SessionLocal()
    try:
        learn_method_cache = {
            lm.name: lm.id
            for lm in session.execute(select(LearnMethod)).scalars()
        }
        before_evo_lm_id = learn_method_cache.get("before_evolution")
        if before_evo_lm_id is None:
            raise RuntimeError("LearnMethod 'before_evolution' not found in database")

        form_id_map = {
            form.name: form.id
            for form in session.execute(select(Form)).scalars()
        }
        included_form_ids = [
            form_id_map[name] for name in INCLUDED_FORM_NAMES if name in form_id_map
        ]
        alola_form_id = form_id_map.get("alola")
        starter_form_id = form_id_map.get("starter")

        move_cache = {
            move.name.lower(): move.id
            for move in session.execute(select(Move)).scalars()
        }

        pokemons = (
            session.query(Pokemon.id, Pokemon.name_pokeapi, Pokemon.form_id)
            .filter(Pokemon.form_id.in_(included_form_ids))
            .all()
        )
    finally:
        session.close()

    LOGGER.info("  %d Pokemon to process (Base, Alola, Starter forms)", len(pokemons))

    total_inherited = 0
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futures = (
            executor.submit(
                _process_pokemon_moves,
                pokemon_id,
                name,
                form_id,
                move_cache,
                before_evo_lm_id,
                alola_form_id,
                starter_form_id,
            )
            for pokemon_id, name, form_id in pokemons
        )
        for future in as_completed(futures):
            total_inherited += future.result() or 0

    print(f"  Previous evolution move inheritance completed: {total_inherited} moves inherited")
