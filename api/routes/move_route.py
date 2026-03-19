"""REST endpoints for Pokemon moves."""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload

from core.db.session import get_db
from core.models import Move, Pokemon, PokemonMove
from core.schemas.move import MoveDetailSchema, MovePokemonSchema, MoveSummarySchema

router = APIRouter(prefix="/moves", tags=["moves"])


def _to_summary(m: Move) -> MoveSummarySchema:
    return MoveSummarySchema(
        id=m.id,
        name=m.name,
        power=m.power,
        accuracy=m.accuracy,
        type=m.type.name,
        category=m.category.name,
        priority=m.priority,
    )


@router.get("/", response_model=list[MoveSummarySchema])
def list_moves(db: Session = Depends(get_db)):
    """List all moves."""
    moves = db.query(Move).options(joinedload(Move.type), joinedload(Move.category)).all()
    return [_to_summary(m) for m in moves]


@router.get("/search", response_model=list[MoveSummarySchema])
def search_moves(
    q: str = Query(..., min_length=1, max_length=100),
    db: Session = Depends(get_db),
):
    """Search moves by name."""
    results = (
        db.query(Move)
        .filter(Move.name.ilike(f"%{q}%"))
        .options(joinedload(Move.type), joinedload(Move.category))
        .limit(20)
        .all()
    )
    return [_to_summary(m) for m in results]


@router.get("/{move_id}", response_model=MoveDetailSchema)
def get_move(move_id: int, db: Session = Depends(get_db)):
    """Get move details with list of Pokémon that learn it."""
    move = (
        db.query(Move)
        .options(joinedload(Move.type), joinedload(Move.category))
        .filter(Move.id == move_id)
        .first()
    )
    if not move:
        raise HTTPException(status_code=404, detail="Move not found")

    # Fetch all Pokémon that learn this move
    pokemon_moves = (
        db.query(PokemonMove)
        .filter(PokemonMove.move_id == move_id)
        .options(
            joinedload(PokemonMove.pokemon).joinedload(Pokemon.species),
            joinedload(PokemonMove.pokemon).joinedload(Pokemon.form),
            joinedload(PokemonMove.learn_method),
        )
        .all()
    )

    learners = []
    for pm in pokemon_moves:
        p = pm.pokemon
        learners.append(
            MovePokemonSchema(
                pokemon_id=p.id,
                pokemon_name=p.species.name_fr,
                pokedex_number=p.species.pokedex_number,
                sprite_url=p.sprite_url,
                form_name=p.form.name if p.form else None,
                learn_method=pm.learn_method.name,
                learn_level=pm.learn_level,
            )
        )

    # Sort: by pokedex number, then form name
    learners.sort(key=lambda x: (x.pokedex_number, x.form_name or ""))

    return MoveDetailSchema(
        id=move.id,
        name=move.name,
        power=move.power,
        accuracy=move.accuracy,
        description=move.description,
        type=move.type.name,
        category=move.category.name,
        damage_type=move.damage_type,
        priority=move.priority,
        pokemon_learners=learners,
    )
