"""
Главный файл FastAPI приложения для платформы профориентационного тестирования

University Career Guidance System - MongoDB Edition
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.core.config import settings
from app.core.database import connect_to_mongo, close_mongo_connection
from app.api.v1.api import api_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Управление жизненным циклом приложения"""
    # Startup
    await connect_to_mongo()
    yield
    # Shutdown
    await close_mongo_connection()


# Создание FastAPI приложения
app = FastAPI(
    lifespan=lifespan,
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="""
    ## Backend для платформы профориентационного тестирования университета

    ### 🎯 Технологии:
    - **Backend**: FastAPI
    - **База данных**: MongoDB (NoSQL)
    - **ODM**: Beanie
    - **Валидация**: Pydantic

    ### Возможности:
    - 🎓 Создание сессий тестирования
    - ❓ Сбор ответов пользователей (оценка 1-5)
    - 🧮 Weighted Scoring Model для расчета совместимости
    - 📊 Определение Top-3 подходящих факультетов

    ### Как использовать:
    1. **POST /api/v1/test/start** - начать тестирование (получить session_id)
    2. **GET /api/v1/questions/** - получить список вопросов
    3. **POST /api/v1/test/answer** - отправить ответ на вопрос (повторить для всех вопросов)
    4. **POST /api/v1/test/finish** - завершить тест и получить Top-3 факультета

    ### Подключение к MongoDB:
    - Поддерживается как локальная MongoDB, так и MongoDB Atlas
    - Настройка через переменную окружения MONGODB_URL
    """,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    docs_url="/docs",  # Swagger UI
    redoc_url="/redoc"  # ReDoc
)

# CORS Middleware - разрешаем запросы с фронтенда
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS_LIST,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Подключение API роутов
app.include_router(api_router, prefix=settings.API_V1_STR)


# Корневой endpoint
@app.get("/")
async def root():
    """Корневой endpoint с информацией о сервисе"""
    return {
        "service": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "database": "MongoDB",
        "status": "running",
        "docs": "/docs",
        "redoc": "/redoc",
        "api": settings.API_V1_STR,
        "endpoints": {
            "start_test": f"{settings.API_V1_STR}/test/start",
            "answer": f"{settings.API_V1_STR}/test/answer",
            "finish_test": f"{settings.API_V1_STR}/test/finish",
            "questions": f"{settings.API_V1_STR}/questions/",
            "faculties": f"{settings.API_V1_STR}/faculties/",
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
