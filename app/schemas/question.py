from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class QuestionBase(BaseModel):
    """Базовая схема вопроса"""
    text: str = Field(..., min_length=5, description="Текст вопроса")
    is_active: bool = True


class QuestionCreate(QuestionBase):
    """Схема для создания вопроса"""
    pass


class QuestionUpdate(BaseModel):
    """Схема для обновления вопроса"""
    text: Optional[str] = Field(None, min_length=5)
    is_active: Optional[bool] = None


class QuestionRead(QuestionBase):
    """Схема для чтения вопроса"""
    id: str  # MongoDB использует строковые ID
    created_at: datetime

    model_config = {"from_attributes": True}
