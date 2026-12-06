from pydantic import BaseModel, ConfigDict, Field
from typing import Literal, Optional
from datetime import date as Date, datetime
from uuid import UUID

Photos = list[str]
Category = Literal['trip', 'work', 'event']

class MomentBase(BaseModel):
    title: str = Field(min_length=1, max_length=120)
    title_en: Optional[str] = Field(default=None, max_length=120)
    location: Optional[str] = Field(default=None, max_length=120)
    category: Optional[Category] = None
    description: Optional[str] = None
    description_en: Optional[str] = None
    date: Optional[Date] = None
    photos: Photos = Field(default_factory=list, max_length=12)

class MomentCreate(MomentBase):
    user_id: Optional[UUID] = None  # sobrescrito pelo backend com o dono da sessão

class MomentUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=120)
    title_en: Optional[str] = Field(default=None, max_length=120)
    location: Optional[str] = Field(default=None, max_length=120)
    category: Optional[Category] = None
    description: Optional[str] = None
    description_en: Optional[str] = None
    date: Optional[Date] = None
    photos: Optional[Photos] = Field(default=None, max_length=12)

class MomentResponse(MomentBase):
    id: UUID
    user_id: UUID
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
