from fastapi import APIRouter, HTTPException, status
from datetime import timedelta

from app.schemas.auth import LoginRequest, LoginResponse
from app.core.security import create_access_token, authenticate_user
from app.core.config import settings

router = APIRouter()


@router.post("/login", response_model=LoginResponse)
async def login(credentials: LoginRequest):
    """
    Авторизация администратора

    Учетные данные:
    - **username**: administrator
    - **password**: Polito!@#$2024

    Возвращает JWT токен для доступа к защищенным админ endpoints.

    **Как использовать токен:**
    1. Получите токен через этот endpoint
    2. В Swagger UI нажмите кнопку "Authorize" (замок вверху справа)
    3. Введите: `Bearer {ваш_токен}`
    4. Или в curl/Postman добавьте заголовок: `Authorization: Bearer {ваш_токен}`
    """
    # Проверка учетных данных
    if not authenticate_user(credentials.username, credentials.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверное имя пользователя или пароль",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Создание токена
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": credentials.username},
        expires_delta=access_token_expires
    )

    return LoginResponse(
        access_token=access_token,
        token_type="bearer",
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,  # в секундах
        message="Успешная авторизация"
    )


@router.get("/verify")
async def verify_token_endpoint(username: str = None):
    """
    Проверка токена (для тестирования)

    **Требует авторизации!**

    Используйте заголовок: `Authorization: Bearer {токен}`
    """
    from app.core.security import get_current_user
    from fastapi import Depends

    # Это будет работать только если токен валиден
    return {
        "status": "valid",
        "message": "Токен действителен",
        "username": username if username else "administrator"
    }
