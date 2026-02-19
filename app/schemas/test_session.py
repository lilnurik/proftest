from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import datetime


class SessionStartRequest(BaseModel):
    """Запрос на создание новой сессии тестирования"""
    course: int = Field(..., ge=1, le=4, description="Курс студента (1-4)")
    gender: str = Field(..., min_length=1, max_length=20, description="Пол")
    full_name: Optional[str] = Field(None, max_length=255, description="ФИО (опционально)")

    @field_validator('course')
    @classmethod
    def validate_course(cls, v):
        if v not in [1, 2, 3, 4]:
            raise ValueError('Курс должен быть от 1 до 4')
        return v


class SessionStartResponse(BaseModel):
    """Ответ при создании сессии тестирования"""
    session_id: str  # MongoDB использует строковые ID
    total_questions: int
    message: str = "Тестирование начато. Удачи!"

    model_config = {"from_attributes": True}
