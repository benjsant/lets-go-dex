"""Database guard for Pokemon species records."""

from sqlalchemy.orm import Session

from core.models import PokemonSpecies

from .utils import commit_if_needed


def upsert_pokemon_species(
    session: Session,
    *,
    id: int,
    pokedex_number: int,
    name_fr: str,
    name_en: str | None = None,
    auto_commit: bool = False,
) -> PokemonSpecies:
    """Insert or update a Pokemon species by internal CSV id."""
    species = session.query(PokemonSpecies).filter_by(id=id).one_or_none()

    if species:
        species.pokedex_number = pokedex_number
        species.name_fr = name_fr
        if name_en is not None:
            species.name_en = name_en
        commit_if_needed(session, auto_commit)
        return species

    species = PokemonSpecies(
        id=id,
        pokedex_number=pokedex_number,
        name_fr=name_fr,
        name_en=name_en,
    )
    session.add(species)
    commit_if_needed(session, auto_commit)
    return species
