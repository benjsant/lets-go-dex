"""Phase 6: Post-process Mega forms.

Copies move learnsets from base Pokemon to their Mega forms.
Handles mega, mega_x, and mega_y form variants.
"""

from sqlalchemy.orm import joinedload

from core.db.guards.pokemon_move import upsert_pokemon_move
from core.db.session import SessionLocal
from core.models import Form, Pokemon, PokemonSpecies


def _inherit_mega_moves_for_form(session, mega_form_id: int, base_form_id: int) -> int:
    """Copy moves from base Pokemon to all Mega forms of the given form type."""
    megas = (
        session.query(Pokemon)
        .filter(Pokemon.form_id == mega_form_id)
        .all()
    )
    inherited_count = 0

    for mega in megas:
        species = session.get(PokemonSpecies, mega.species_id)
        if not species:
            print(f"  [WARN] No species found for Pokemon id={mega.id}")
            continue

        base = (
            session.query(Pokemon)
            .join(PokemonSpecies)
            .options(joinedload(Pokemon.moves))
            .filter(
                Pokemon.form_id == base_form_id,
                PokemonSpecies.pokedex_number == species.pokedex_number,
            )
            .one_or_none()
        )

        if not base:
            print(
                f"  [WARN] No base form found for {mega.name_pokepedia} "
                f"(pokedex={species.pokedex_number})"
            )
            continue

        for bm in base.moves:
            _, created = upsert_pokemon_move(
                session,
                pokemon_id=mega.id,
                move_id=bm.move_id,
                learn_method_id=bm.learn_method_id,
                learn_level=bm.learn_level,
            )
            if created:
                inherited_count += 1

    return inherited_count


def run():
    """Handle Mega evolution move inheritance for all Mega form variants."""
    session = SessionLocal()
    try:
        forms = {f.name: f.id for f in session.query(Form).all()}
        base_form_id = forms.get("base")

        if base_form_id is None:
            print("  [ERROR] Base form not found in database")
            return

        total_inherited = 0
        for mega_form_name in ("mega", "mega_x", "mega_y"):
            mega_form_id = forms.get(mega_form_name)
            if mega_form_id is None:
                continue
            count = _inherit_mega_moves_for_form(session, mega_form_id, base_form_id)
            total_inherited += count

        session.commit()
        print(f"  Mega form post-processing completed: {total_inherited} moves inherited")
    finally:
        session.close()
