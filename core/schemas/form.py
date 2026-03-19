"""Pydantic schemas for Form API responses."""

from pydantic import BaseModel


class FormSchema(BaseModel):
    id: int
    name: str

    model_config = {"from_attributes": True}
