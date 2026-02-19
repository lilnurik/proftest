from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from fastapi import HTTPException, status, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from app.core.config import settings
from app.schemas.auth import TokenData

# Security scheme для Swagger UI
security = HTTPBearer()


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """
    Создать JWT токен

    Args:
        data: Данные для токена
        expires_delta: Время жизни токена

    Returns:
        JWT токен
    """
    to_encode = data.copy()

    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)

    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

    return encoded_jwt


def verify_token(token: str) -> TokenData:
    """
    Проверить JWT токен

    Args:
        token: JWT токен

    Returns:
        TokenData с данными пользователя

    Raises:
        HTTPException: Если токен невалиден
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Не удалось проверить учетные данные",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        username: str = payload.get("sub")

        if username is None:
            raise credentials_exception

        token_data = TokenData(username=username)
        return token_data

    except JWTError:
        raise credentials_exception


async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> str:
    """
    Получить текущего пользователя из JWT токена

    Dependency для защищенных endpoints

    Args:
        credentials: HTTP Authorization credentials

    Returns:
        Имя пользователя

    Raises:
        HTTPException: Если токен невалиден
    """
    token = credentials.credentials
    token_data = verify_token(token)

    if token_data.username is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Не удалось проверить учетные данные"
        )

    return token_data.username


def authenticate_user(username: str, password: str) -> bool:
    """
    Проверить учетные данные пользователя

    Args:
        username: Имя пользователя
        password: Пароль

    Returns:
        True если учетные данные верны, False иначе
    """
    # Простая проверка для администратора
    if username == settings.ADMIN_USERNAME and password == settings.ADMIN_PASSWORD:
        return True

    return False
