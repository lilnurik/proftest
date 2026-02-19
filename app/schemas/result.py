from pydantic import BaseModel, Field
from typing import List
from datetime import datetime


class FacultyScore(BaseModel):
    """Информация о факультете с баллами"""
    faculty_id: str  # MongoDB использует строковые ID
    faculty_name: str
    faculty_description: str
    score_raw: float = Field(..., description="Сырой балл")
    percentage: float = Field(..., description="Процент совместимости")
    rank: int = Field(..., description="Позиция в рейтинге (1, 2, 3)")

    model_config = {"from_attributes": True}


class TestFinishResponse(BaseModel):
    """Ответ при завершении теста с результатами"""
    session_id: str  # MongoDB использует строковые ID
    completed_at: datetime
    total_answers: int
    top_faculties: List[FacultyScore] = Field(
        ...,
        description="Топ-3 наиболее подходящих факультета"
    )
    message: str = "Тестирование успешно завершено!"
