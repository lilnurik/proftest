from typing import Generator
from sqlalchemy.orm import Session
from fastapi import Depends

from app.core.database import SessionLocal
from app.core.config import settings


def get_db() -> Generator[Session, None, None]:
    """
    Dependency для получения сессии БД

    Используется в FastAPI endpoints через Depends(get_db)
    Автоматически закрывает сессию после завершения запроса
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_settings():
    """Dependency для получения настроек приложения"""
    return settings
