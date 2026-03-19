"""REST endpoints for Pokemon types and effectiveness."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from core.db.session import get_db
from core.models import Type, TypeEffectiveness
from core.schemas.type import TypeEffectivenessSchema, TypeSchema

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
