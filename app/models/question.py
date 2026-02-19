from beanie import Document
from pydantic import Field
from datetime import datetime


class Question(Document):
    """Модель вопроса профориентационного теста (MongoDB)"""

    text: str = Field(..., min_length=5)
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "questions"  # Название коллекции в MongoDB
        indexes = [
            "is_active",
            "created_at"
        ]

    class Config:
        json_schema_extra = {
            "example": {
                "text": "Мне нравится решать математические задачи и работать с числами",
                "is_active": True
            }
        }
