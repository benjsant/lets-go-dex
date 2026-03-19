"""Pydantic schemas for Move API responses."""

from typing import Optional

from pydantic import BaseModel


class MoveSummarySchema(BaseModel):
    id: int
    name: str
    power: Optional[int] = None
    accuracy: Optional[int] = None
    type: str
    category: str
    priority: int

    model_config = {"from_attributes": True}


class MoveDetailSchema(MoveSummarySchema):
    description: Optional[str] = None
    damage_type: Optional[str] = None

    model_config = {"from_attributes": True}
