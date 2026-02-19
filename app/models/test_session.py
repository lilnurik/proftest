from beanie import Document
from pydantic import Field
from datetime import datetime
from typing import Optional


class TestSession(Document):
    """Модель сессии прохождения профориентационного теста (MongoDB)"""

    full_name: Optional[str] = Field(None, max_length=255)
    course: int = Field(..., ge=1, le=4, description="Курс: 1-4")
    gender: str = Field(..., max_length=20)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    is_completed: bool = False

    class Settings:
        name = "test_sessions"  # Название коллекции в MongoDB
        indexes = [
            "created_at",
            "is_completed",
            "course"
        ]

    class Config:
        json_schema_extra = {
            "example": {
                "full_name": "Иванов Иван Иванович",
                "course": 2,
                "gender": "male",
                "is_completed": False
            }
        }
