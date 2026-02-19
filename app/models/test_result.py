from beanie import Document
from pydantic import Field
from datetime import datetime


class TestResult(Document):
    """Модель результата профориентационного теста (MongoDB)"""

    session_id: str = Field(..., description="ID сессии тестирования")
    faculty_id: str = Field(..., description="ID факультета")
    score_raw: float = Field(..., description="Сырой балл")
    percentage: float = Field(..., description="Процент совместимости")
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Settings:
        name = "test_results"  # Название коллекции в MongoDB
        indexes = [
            "session_id",
            "faculty_id",
            "created_at",
            "percentage"
        ]

    class Config:
        json_schema_extra = {
            "example": {
                "session_id": "507f1f77bcf86cd799439011",
                "faculty_id": "507f1f77bcf86cd799439012",
                "score_raw": 87.5,
                "percentage": 62.4
            }
        }
