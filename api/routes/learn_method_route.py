"""REST endpoints for move learn methods."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from core.db.session import get_db
from core.models import LearnMethod
from core.schemas.learn_method import LearnMethodSchema

router = APIRouter(prefix="/learn-methods", tags=["learn-methods"])


@router.get("/", response_model=list[LearnMethodSchema])
def list_learn_methods(db: Session = Depends(get_db)):
    """List all learn methods (level_up, ct, move_tutor, etc.)."""
    methods = db.query(LearnMethod).order_by(LearnMethod.id).all()
    return [LearnMethodSchema(id=m.id, name=m.name) for m in methods]
