from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class FacultyBase(BaseModel):
    """Базовая схема факультета"""
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    is_active: bool = True


class FacultyCreate(FacultyBase):
    """Схема для создания факультета"""
    pass


class FacultyUpdate(BaseModel):
    """Схема для обновления факультета"""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    is_active: Optional[bool] = None


class FacultyRead(FacultyBase):
    """Схема для чтения факультета"""
    id: str  # MongoDB использует строковые ID
    created_at: datetime

    model_config = {"from_attributes": True}
