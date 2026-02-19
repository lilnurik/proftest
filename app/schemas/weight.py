from pydantic import BaseModel, Field
from typing import Optional


class WeightBase(BaseModel):
    """Базовая схема веса вопроса для факультета"""
    question_id: str = Field(..., description="ID вопроса")
    faculty_id: str = Field(..., description="ID факультета")
    weight: float = Field(..., description="Коэффициент влияния вопроса на факультет")


class WeightCreate(WeightBase):
    """Схема для создания веса"""
    pass


class WeightUpdate(BaseModel):
    """Схема для обновления веса"""
    weight: float


class WeightRead(WeightBase):
    """Схема для чтения веса"""
    id: str  # MongoDB использует строковые ID

    model_config = {"from_attributes": True}
