from beanie import Document
from pydantic import Field


class UserAnswer(Document):
    """Модель ответа пользователя на вопрос (MongoDB)"""

    session_id: str = Field(..., description="ID сессии тестирования")
    question_id: str = Field(..., description="ID вопроса")
    answer_value: int = Field(..., ge=1, le=5, description="Оценка: 1-5")

    class Settings:
        name = "user_answers"  # Название коллекции в MongoDB
        indexes = [
            "session_id",
            "question_id",
            [("session_id", 1), ("question_id", 1)]  # Составной индекс для уникальности
        ]

    class Config:
        json_schema_extra = {
            "example": {
                "session_id": "507f1f77bcf86cd799439011",
                "question_id": "507f1f77bcf86cd799439012",
                "answer_value": 4
            }
        }
