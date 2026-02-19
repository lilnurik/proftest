from motor.motor_asyncio import AsyncIOMotorClient
from beanie import init_beanie
from typing import Optional

from app.core.config import settings

# MongoDB client
client: Optional[AsyncIOMotorClient] = None


async def connect_to_mongo():
    """Подключение к MongoDB при старте приложения"""
    global client
    client = AsyncIOMotorClient(settings.MONGODB_URL)

    # Импорт всех моделей для Beanie
    from app.models.faculty import Faculty
    from app.models.question import Question
    from app.models.question_faculty_weight import QuestionFacultyWeight
    from app.models.test_session import TestSession
    from app.models.user_answer import UserAnswer
    from app.models.test_result import TestResult

    # Инициализация Beanie
    await init_beanie(
        database=client[settings.MONGODB_DB_NAME],
        document_models=[
            Faculty,
            Question,
            QuestionFacultyWeight,
            TestSession,
            UserAnswer,
            TestResult
        ]
    )

    print(f"✅ Подключено к MongoDB: {settings.MONGODB_DB_NAME}")


async def close_mongo_connection():
    """Закрытие подключения к MongoDB при остановке приложения"""
    global client
    if client:
        client.close()
        print("👋 Отключено от MongoDB")


def get_database():
    """Получить database объект MongoDB"""
    return client[settings.MONGODB_DB_NAME]
