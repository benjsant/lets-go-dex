"""REST endpoints for Pokemon data."""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload

from core.db.session import get_db
from core.models import EvolutionCondition, Pokemon, PokemonDescription, PokemonSpecies, Type, TypeEffectiveness
from core.models.pokemon_move import PokemonMove
from core.models.pokemon_type import PokemonType
from core.models.move import Move
from core.schemas.pokemon import (
    EvolutionConditionSchema,
    PokemonDetailSchema,
    PokemonMoveSchema,
    PokemonSummarySchema,
    PreEvolutionSchema,
    TypeMatchupSchema,
)

router = APIRouter(prefix="/pokemon", tags=["pokemon"])


@router.get("/", response_model=list[PokemonSummarySchema])
def list_pokemon(db: Session = Depends(get_db)):
    """List all Pokemon with basic info."""
    pokemons = (
        db.query(Pokemon)
        .options(
            joinedload(Pokemon.species),
            joinedload(Pokemon.types).joinedload(PokemonType.type),
            joinedload(Pokemon.form),
        )
        .all()
    )
    return [
        PokemonSummarySchema(
            id=p.id,
            name=p.species.name_fr,
            pokedex_number=p.species.pokedex_number,
            types=[pt.type.name for pt in sorted(p.types, key=lambda t: t.slot)],
            sprite_url=p.sprite_url,
            form_name=p.form.name if p.form else None,
        )
        for p in pokemons
    ]


@router.get("/search", response_model=list[PokemonSummarySchema])
def search_pokemon(
    q: str = Query(..., min_length=1, max_length=100),
    db: Session = Depends(get_db),
):
    """Search Pokemon by name."""
    from core.models import PokemonSpecies

    results = (
        db.query(Pokemon)
        .join(Pokemon.species)
        .filter(PokemonSpecies.name_fr.ilike(f"%{q}%"))
        .options(
            joinedload(Pokemon.species),
            joinedload(Pokemon.types).joinedload(PokemonType.type),
            joinedload(Pokemon.form),
        )
        .limit(20)
        .all()
    )
    return [
        PokemonSummarySchema(
            id=p.id,
            name=p.species.name_fr,
            pokedex_number=p.species.pokedex_number,
            types=[pt.type.name for pt in sorted(p.types, key=lambda t: t.slot)],
            sprite_url=p.sprite_url,
            form_name=p.form.name if p.form else None,
        )
        for p in results
    ]


@router.get("/{pokemon_id}", response_model=PokemonDetailSchema)
def get_pokemon(pokemon_id: int, db: Session = Depends(get_db)):
    """Get detailed Pokemon info including description and audio URL."""
    pokemon = (
        db.query(Pokemon)
        .options(
            joinedload(Pokemon.species),
            joinedload(Pokemon.stats),
            joinedload(Pokemon.types).joinedload(PokemonType.type),
            joinedload(Pokemon.form),
            joinedload(Pokemon.moves).joinedload(PokemonMove.move).joinedload(Move.type),
            joinedload(Pokemon.moves).joinedload(PokemonMove.move).joinedload(Move.category),
            joinedload(Pokemon.moves).joinedload(PokemonMove.learn_method),
            joinedload(Pokemon.descriptions),
        )
        .filter(Pokemon.id == pokemon_id)
        .first()
    )
    if not pokemon:
        raise HTTPException(status_code=404, detail="Pokemon not found")

    desc = next((d for d in pokemon.descriptions if d.language == "fr"), None)

    # Batch-load evolution data to avoid N+1 queries
    # Forward evolutions: what this Pokemon evolves INTO
    fwd_conditions = (
        db.query(EvolutionCondition)
        .filter(EvolutionCondition.from_species_id == pokemon.species_id)
        .all()
    )
    # Backward evolutions: what evolves INTO this Pokemon (pre-evolutions)
    bwd_conditions = (
        db.query(EvolutionCondition)
        .filter(EvolutionCondition.to_species_id == pokemon.species_id)
        .all()
    )

    # Collect all species IDs we need to resolve
    related_species_ids = (
        [evo.to_species_id for evo in fwd_conditions]
        + [evo.from_species_id for evo in bwd_conditions]
    )

    # For Alola forms without direct evolution data, look up Kanto counterparts
    is_alola = pokemon.name_pokeapi.endswith("-alola")
    alola_fwd: list[EvolutionCondition] = []
    alola_bwd: list[EvolutionCondition] = []
    alola_pokedex_map: dict[int, PokemonSpecies] = {}  # pokedex_number → alola species
    alola_pokemon_map: dict[int, Pokemon] = {}  # species_id → alola pokemon

    if is_alola and not fwd_conditions and not bwd_conditions:
        # Find the Kanto species with the same pokedex_number
        kanto_species = (
            db.query(PokemonSpecies)
            .filter(
                PokemonSpecies.pokedex_number == pokemon.species.pokedex_number,
                PokemonSpecies.id != pokemon.species_id,
            )
            .first()
        )
        if kanto_species:
            alola_fwd = (
                db.query(EvolutionCondition)
                .filter(EvolutionCondition.from_species_id == kanto_species.id)
                .all()
            )
            alola_bwd = (
                db.query(EvolutionCondition)
                .filter(EvolutionCondition.to_species_id == kanto_species.id)
                .all()
            )
            # Build maps: for each pokedex_number in the chain, find Alola equivalents
            chain_pokedex_nums = set()
            for evo in alola_fwd:
                s = db.get(PokemonSpecies, evo.to_species_id)
                if s:
                    chain_pokedex_nums.add(s.pokedex_number)
            for evo in alola_bwd:
                s = db.get(PokemonSpecies, evo.from_species_id)
                if s:
                    chain_pokedex_nums.add(s.pokedex_number)

            # Find Alola species for those pokedex numbers
            if chain_pokedex_nums:
                alola_species_list = (
                    db.query(PokemonSpecies)
                    .filter(PokemonSpecies.pokedex_number.in_(chain_pokedex_nums))
                    .all()
                )
                for s in alola_species_list:
                    p = db.query(Pokemon).filter(
                        Pokemon.species_id == s.id,
                        Pokemon.name_pokeapi.endswith("-alola"),
                    ).first()
                    if p:
                        alola_pokedex_map[s.pokedex_number] = s
                        alola_pokemon_map[s.id] = p

                related_species_ids.extend(
                    [evo.to_species_id for evo in alola_fwd]
                    + [evo.from_species_id for evo in alola_bwd]
                )

    # Resolve all species and pokemon in batch
    species_map: dict[int, PokemonSpecies] = {}
    pokemon_map: dict[int, Pokemon] = {}
    if related_species_ids:
        species_map = {
            s.id: s
            for s in db.query(PokemonSpecies).filter(PokemonSpecies.id.in_(related_species_ids)).all()
        }
        pokemon_map = {
            p.species_id: p
            for p in db.query(Pokemon).filter(Pokemon.species_id.in_(related_species_ids)).all()
        }

    def _resolve_target(evo: EvolutionCondition, use_alola: bool = False) -> EvolutionConditionSchema | None:
        to_species = species_map.get(evo.to_species_id)
        if not to_species:
            return None
        # If Alola mapping requested, try to find Alola equivalent
        target_species = to_species
        target_pokemon = pokemon_map.get(evo.to_species_id)
        alternate = False
        if use_alola:
            alola_sp = alola_pokedex_map.get(to_species.pokedex_number)
            if alola_sp:
                alola_pk = alola_pokemon_map.get(alola_sp.id)
                if alola_pk:
                    target_species = alola_sp
                    target_pokemon = alola_pk
            alternate = True
        return EvolutionConditionSchema(
            trigger=evo.trigger,
            min_level=evo.min_level,
            item_name=evo.item_name,
            item_name_fr=evo.item_name_fr,
            to_pokemon_id=target_pokemon.id if target_pokemon else 0,
            to_pokedex_number=target_species.pokedex_number,
            to_name=target_species.name_fr,
            to_sprite_url=target_pokemon.sprite_url if target_pokemon else None,
            is_alternate_form=alternate,
        )

    def _resolve_source(evo: EvolutionCondition, use_alola: bool = False) -> PreEvolutionSchema | None:
        from_species = species_map.get(evo.from_species_id)
        if not from_species:
            return None
        source_species = from_species
        source_pokemon = pokemon_map.get(evo.from_species_id)
        alternate = False
        if use_alola:
            alola_sp = alola_pokedex_map.get(from_species.pokedex_number)
            if alola_sp:
                alola_pk = alola_pokemon_map.get(alola_sp.id)
                if alola_pk:
                    source_species = alola_sp
                    source_pokemon = alola_pk
            alternate = True
        return PreEvolutionSchema(
            trigger=evo.trigger,
            min_level=evo.min_level,
            item_name=evo.item_name,
            item_name_fr=evo.item_name_fr,
            from_pokemon_id=source_pokemon.id if source_pokemon else 0,
            from_pokedex_number=source_species.pokedex_number,
            from_name=source_species.name_fr,
            from_sprite_url=source_pokemon.sprite_url if source_pokemon else None,
            is_alternate_form=alternate,
        )

    # Build forward evolutions
    evolutions = []
    for evo in fwd_conditions:
        schema = _resolve_target(evo)
        if schema:
            evolutions.append(schema)
    # Alola fallback forward evolutions
    if not evolutions and alola_fwd:
        for evo in alola_fwd:
            schema = _resolve_target(evo, use_alola=True)
            if schema:
                evolutions.append(schema)

    # Build pre-evolutions
    pre_evolutions = []
    for evo in bwd_conditions:
        schema = _resolve_source(evo)
        if schema:
            pre_evolutions.append(schema)
    # Alola fallback pre-evolutions
    if not pre_evolutions and alola_bwd:
        for evo in alola_bwd:
            schema = _resolve_source(evo, use_alola=True)
            if schema:
                pre_evolutions.append(schema)

    # Compute type matchups (weaknesses / resistances / immunities)
    pokemon_type_ids = [pt.type_id for pt in pokemon.types]
    all_types = {t.id: t.name for t in db.query(Type).all()}
    effectiveness_rows = (
        db.query(TypeEffectiveness)
        .filter(TypeEffectiveness.defending_type_id.in_(pokemon_type_ids))
        .all()
    )
    # Multiply multipliers for dual-type Pokemon
    matchup: dict[int, float] = {}
    for atk_id in all_types:
        matchup[atk_id] = 1.0
    for row in effectiveness_rows:
        matchup[row.attacking_type_id] *= float(row.multiplier)

    weaknesses = [
        TypeMatchupSchema(type_name=all_types[tid], multiplier=m)
        for tid, m in sorted(matchup.items(), key=lambda x: -x[1])
        if m > 1
    ]
    resistances = [
        TypeMatchupSchema(type_name=all_types[tid], multiplier=m)
        for tid, m in sorted(matchup.items(), key=lambda x: x[1])
        if 0 < m < 1
    ]
    immunities = [all_types[tid] for tid, m in matchup.items() if m == 0]

    return PokemonDetailSchema(
        id=pokemon.id,
        name=pokemon.species.name_fr,
        pokedex_number=pokemon.species.pokedex_number,
        form=pokemon.form.name,
        types=[pt.type.name for pt in sorted(pokemon.types, key=lambda t: t.slot)],
        stats=pokemon.stats,
        height_m=float(pokemon.height_m),
        weight_kg=float(pokemon.weight_kg),
        sprite_url=pokemon.sprite_url,
        description=desc.text if desc else None,
        audio_url=f"/tts/pokemon/{pokemon.id}/audio" if desc and desc.audio_path else None,
        weaknesses=weaknesses,
        resistances=resistances,
        immunities=immunities,
        moves=[
            PokemonMoveSchema(
                move_name=pm.move.name,
                move_type=pm.move.type.name,
                power=pm.move.power,
                accuracy=pm.move.accuracy,
                category=pm.move.category.name,
                learn_method=pm.learn_method.name,
                learn_level=pm.learn_level,
            )
            for pm in sorted(pokemon.moves, key=lambda m: (m.learn_method_id, m.learn_level or 0))
        ],
        pre_evolutions=pre_evolutions,
        evolutions=evolutions,
    )
