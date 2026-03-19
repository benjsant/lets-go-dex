"""REST endpoints for Pokemon types and effectiveness."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from core.db.session import get_db
from core.models import Type, TypeEffectiveness
from core.schemas.type import TypeDetailSchema, TypeEffectivenessSchema, TypeSchema

router = APIRouter(prefix="/types", tags=["types"])


@router.get("/", response_model=list[TypeSchema])
def list_types(db: Session = Depends(get_db)):
    """List all types."""
    types = db.query(Type).all()
    return [TypeSchema(id=t.id, name=t.name) for t in types]


@router.get("/effectiveness", response_model=list[TypeEffectivenessSchema])
def get_effectiveness_matrix(db: Session = Depends(get_db)):
    """Get full type effectiveness matrix."""
    types = {t.id: t.name for t in db.query(Type).all()}
    rules = db.query(TypeEffectiveness).all()

    return [
        TypeEffectivenessSchema(
            attacking_type=types.get(r.attacking_type_id, "unknown"),
            defending_type=types.get(r.defending_type_id, "unknown"),
            multiplier=float(r.multiplier),
        )
        for r in rules
    ]


@router.get("/{type_id}", response_model=TypeDetailSchema)
def get_type_detail(type_id: int, db: Session = Depends(get_db)):
    """Get a single type with full offensive and defensive matchups."""
    poke_type = db.query(Type).filter(Type.id == type_id).first()
    if not poke_type:
        raise HTTPException(status_code=404, detail="Type not found")

    type_names = {t.id: t.name for t in db.query(Type).all()}

    # Offensive: this type attacking others
    offensive = (
        db.query(TypeEffectiveness)
        .filter(TypeEffectiveness.attacking_type_id == type_id)
        .all()
    )

    # Defensive: other types attacking this type
    defensive = (
        db.query(TypeEffectiveness)
        .filter(TypeEffectiveness.defending_type_id == type_id)
        .all()
    )

    super_effective = []
    not_effective = []
    no_effect = []
    for r in offensive:
        name = type_names.get(r.defending_type_id, "unknown")
        m = float(r.multiplier)
        if m == 2.0:
            super_effective.append(name)
        elif m == 0.5:
            not_effective.append(name)
        elif m == 0.0:
            no_effect.append(name)

    weak_to = []
    resistant_to = []
    immune_to = []
    for r in defensive:
        name = type_names.get(r.attacking_type_id, "unknown")
        m = float(r.multiplier)
        if m == 2.0:
            weak_to.append(name)
        elif m == 0.5:
            resistant_to.append(name)
        elif m == 0.0:
            immune_to.append(name)

    return TypeDetailSchema(
        id=poke_type.id,
        name=poke_type.name,
        super_effective_against=super_effective,
        not_effective_against=not_effective,
        no_effect_against=no_effect,
        weak_to=weak_to,
        resistant_to=resistant_to,
        immune_to=immune_to,
    )
