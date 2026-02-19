from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    """Запрос на авторизацию"""
    username: str = Field(..., min_length=3, max_length=50, description="Имя пользователя")
    password: str = Field(..., min_length=6, description="Пароль")

    model_config = {
        "json_schema_extra": {
            "example": {
                "username": "administrator",
                "password": "Polito!@#$2024"
            }
        }
    }


class LoginResponse(BaseModel):
    """Ответ при успешной авторизации"""
    access_token: str = Field(..., description="JWT токен для доступа")
    token_type: str = Field(default="bearer", description="Тип токена")
    expires_in: int = Field(..., description="Срок действия токена в секундах")
    message: str = Field(default="Успешная авторизация", description="Сообщение")

    model_config = {"from_attributes": True}


class TokenData(BaseModel):
    """Данные из JWT токена"""
    username: str | None = None
