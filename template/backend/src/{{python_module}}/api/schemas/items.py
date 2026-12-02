from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from ...domain.items import DESCRIPTION_MAX_LENGTH, NAME_MAX_LENGTH


class ItemWrite(BaseModel):
    """Corps des requêtes POST et PUT."""

    name: str = Field(min_length=1, max_length=NAME_MAX_LENGTH, examples=["Clavier"])
    description: str | None = Field(default=None, max_length=DESCRIPTION_MAX_LENGTH)


class ItemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    description: str | None
    created_at: datetime
    updated_at: datetime


class ItemPageRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    items: list[ItemRead]
    total: int
    limit: int
    offset: int
