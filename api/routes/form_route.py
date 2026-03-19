"""REST endpoints for Pokemon forms."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from core.db.session import get_db
from core.models import Form
from core.schemas.form import FormSchema

router = APIRouter(prefix="/forms", tags=["forms"])


@router.get("/", response_model=list[FormSchema])
def list_forms(db: Session = Depends(get_db)):
    """List all available forms (base, alola, mega, starter, etc.)."""
    forms = db.query(Form).order_by(Form.id).all()
    return [FormSchema(id=f.id, name=f.name) for f in forms]
