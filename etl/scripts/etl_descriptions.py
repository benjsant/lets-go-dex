"""Phase 7: Fetch official Pokemon descriptions from PokeAPI.

Downloads the French flavor text from PokeAPI pokemon-species endpoint.
Priority: lets-go-pikachu > lets-go-eevee > latest available FR entry.
Re-runnable: updates existing descriptions if content changed.
"""

from __future__ import annotations

import logging
import time
from typing import Optional

import requests
from sqlalchemy.orm import Session

from core.db.session import SessionLocal
from core.models import Pokemon, PokemonDescription

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
LOGGER = logging.getLogger(__name__)

POKEAPI_SPECIES_URL = "https://pokeapi.co/api/v2/pokemon-species/{}"
REQUEST_DELAY = 0.1
REQUEST_TIMEOUT = 10
MAX_RETRIES = 3
RETRY_DELAY = 2

# Preferred game versions in order of priority
PREFERRED_VERSIONS = ["lets-go-pikachu", "lets-go-eevee", "sword", "shield", "ultra-sun", "ultra-moon", "sun", "moon", "x", "y"]


def _fetch_french_description(species_id: int) -> Optional[str]:
    """Fetch French flavor text from PokeAPI for a species."""
    for attempt in range(MAX_RETRIES):
        try:
            response = requests.get(
                POKEAPI_SPECIES_URL.format(species_id),
                timeout=REQUEST_TIMEOUT,
            )
            if response.status_code == 200:
                data = response.json()
                fr_entries = [
                    e for e in data.get("flavor_text_entries", [])
                    if e.get("language", {}).get("name") == "fr"
                ]
                if not fr_entries:
                    return None

                # Try preferred versions first
                for version in PREFERRED_VERSIONS:
                    for entry in fr_entries:
                        if entry.get("version", {}).get("name") == version:
                            return _clean_text(entry["flavor_text"])

                # Fallback to last FR entry
                return _clean_text(fr_entries[-1]["flavor_text"])

            LOGGER.warning("HTTP %s for species %s", response.status_code, species_id)
        except (requests.RequestException, KeyError, ValueError) as exc:
            LOGGER.warning("Request failed for species %s: %s", species_id, exc)
        time.sleep(RETRY_DELAY)
    return None


def _clean_text(text: str) -> str:
    """Clean PokeAPI flavor text (remove form feeds, normalize whitespace)."""
    return text.replace("\f", " ").replace("\n", " ").replace("  ", " ").strip()


def run():
    """Fetch or update official descriptions for all Pokemon."""
    db: Session = SessionLocal()
    try:
        pokemons = db.query(Pokemon).all()
        created = updated = skipped = 0
        seen_species: set[int] = set()

        for pokemon in pokemons:
            # PokeAPI species = pokedex number, fetch once per species
            species_id = pokemon.species_id

            existing = (
                db.query(PokemonDescription)
                .filter_by(pokemon_id=pokemon.id, language="fr")
                .first()
            )

            # Skip if already has a real description (not auto-generated)
            if existing and not existing.text.startswith(pokemon.species.name_fr + " est un Pokémon de type"):
                skipped += 1
                continue

            # Only fetch from PokeAPI once per species
            if species_id not in seen_species:
                seen_species.add(species_id)

            pokedex_num = pokemon.species.pokedex_number
            description = _fetch_french_description(pokedex_num)
            time.sleep(REQUEST_DELAY)

            if not description:
                skipped += 1
                continue

            if existing:
                if existing.text != description:
                    existing.text = description
                    updated += 1
                else:
                    skipped += 1
            else:
                db.add(PokemonDescription(
                    pokemon_id=pokemon.id,
                    language="fr",
                    text=description,
                ))
                created += 1

        db.commit()
        print(f"  Descriptions: {created} created, {updated} updated, {skipped} skipped")
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
