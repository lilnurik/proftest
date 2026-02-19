from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List
import json


class Settings(BaseSettings):
    """Настройки приложения через переменные окружения"""

    # Основные настройки
    PROJECT_NAME: str = "University Career Guidance System"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"

    # MongoDB база данных
    MONGODB_URL: str = "mongodb://localhost:27017"
    MONGODB_DB_NAME: str = "proftest_db"

    # CORS
    CORS_ORIGINS: str = '["http://localhost:3000","http://localhost:8000"]'

    @property
    def CORS_ORIGINS_LIST(self) -> List[str]:
        """Преобразование CORS_ORIGINS из JSON строки в список"""
        try:
            return json.loads(self.CORS_ORIGINS)
        except:
            return ["http://localhost:3000", "http://localhost:8000"]

    # Режим разработки
    DEBUG: bool = True

    # Настройки JWT аутентификации
    SECRET_KEY: str = "your-secret-key-change-in-production-please-make-it-very-long-and-random"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24 часа

    # Учетные данные администратора
    ADMIN_USERNAME: str = "administrator"
    ADMIN_PASSWORD: str = "Polito!@#$2024"

    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=True,
        extra="ignore"
    )


settings = Settings()
