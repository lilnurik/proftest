from beanie import Document
from pydantic import Field
from datetime import datetime
from typing import Optional


class Faculty(Document):
    """Модель факультета университета (MongoDB)"""

    name: str = Field(..., max_length=255)
    description: Optional[str] = None
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "faculties"  # Название коллекции в MongoDB
        indexes = [
            "name",  # Индекс для быстрого поиска по имени
            "is_active"
        ]

    class Config:
        json_schema_extra = {
            "example": {
                "name": "Факультет информационных технологий",
                "description": "Программирование, AI, кибербезопасность",
                "is_active": True
            }
        }
