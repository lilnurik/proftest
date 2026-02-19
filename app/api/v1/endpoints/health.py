from fastapi import APIRouter
from app.core.config import settings
from app.core.database import get_database

router = APIRouter()


@router.get("/health")
async def health_check():
    """Проверка работоспособности приложения"""
    return {
        "status": "healthy",
        "service": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "database": "MongoDB"
    }


@router.get("/health/db")
async def health_check_db():
    """Проверка подключения к базе данных MongoDB"""
    try:
        db = get_database()
        # Проверяем подключение
        await db.command("ping")
        return {
            "status": "healthy",
            "database": "MongoDB connected",
            "db_name": settings.MONGODB_DB_NAME
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "database": "MongoDB disconnected",
            "error": str(e)
        }
