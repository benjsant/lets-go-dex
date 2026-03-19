"""Pydantic schemas for LearnMethod API responses."""

from pydantic import BaseModel


class LearnMethodSchema(BaseModel):
    id: int
    name: str

    model_config = {"from_attributes": True}
