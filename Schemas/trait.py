from pydantic import BaseModel, ConfigDict, Field
from typing import Literal, Optional
from datetime import datetime
from uuid import UUID

Kind = Literal['value', 'hobby']

class TraitBase(BaseModel):
    kind: Kind
    title: str = Field(min_length=1, max_length=40)
    title_en: Optional[str] = Field(default=None, max_length=40)
    description: Optional[str] = Field(default=None, max_length=400)
    description_en: Optional[str] = Field(default=None, max_length=400)
    icon: Optional[str] = Field(default=None, max_length=100)
    position: int = 0

class TraitCreate(TraitBase):
    user_id: Optional[UUID] = None  # sobrescrito pelo backend com o dono da sessão

class TraitUpdate(BaseModel):
    kind: Optional[Kind] = None
    title: Optional[str] = Field(default=None, min_length=1, max_length=40)
    title_en: Optional[str] = Field(default=None, max_length=40)
    description: Optional[str] = Field(default=None, max_length=400)
    description_en: Optional[str] = Field(default=None, max_length=400)
    icon: Optional[str] = Field(default=None, max_length=100)
    position: Optional[int] = None

class TraitResponse(TraitBase):
    id: UUID
    user_id: UUID
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
