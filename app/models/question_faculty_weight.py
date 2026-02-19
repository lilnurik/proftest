from beanie import Document, Link
from pydantic import Field
from typing import Optional

from app.models.question import Question
from app.models.faculty import Faculty


class QuestionFacultyWeight(Document):
    """
    КЛЮЧЕВАЯ модель для Weighted Scoring Model (MongoDB)

    Хранит вес влияния каждого вопроса на каждый факультет
    Формула подсчета: facultyScore += answer_value × weight
    """

    question_id: str = Field(..., description="ID вопроса")
    faculty_id: str = Field(..., description="ID факультета")
    weight: float = Field(..., description="Коэффициент влияния (0.0 - 3.0)")

    class Settings:
        name = "question_faculty_weights"  # Название коллекции в MongoDB
        indexes = [
            "question_id",
            "faculty_id",
            [("question_id", 1), ("faculty_id", 1)]  # Составной индекс
        ]

    class Config:
        json_schema_extra = {
            "example": {
                "question_id": "507f1f77bcf86cd799439011",
                "faculty_id": "507f1f77bcf86cd799439012",
                "weight": 2.5
            }
        }
