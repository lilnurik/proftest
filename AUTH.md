# 🔐 Аутентификация в Admin Panel

Система аутентификации для защиты административных endpoints с использованием JWT токенов.

## Учетные данные

**Логин**: `administrator`
**Пароль**: `Polito!@#$2024`

**Срок действия токена**: 24 часа (1440 минут)

---

## 🚀 Быстрый старт

### 1. Установка зависимостей

Установите новые зависимости для JWT:

```bash
pip install -r requirements.txt
```

Новые библиотеки:
- `python-jose[cryptography]` - для работы с JWT токенами
- `passlib[bcrypt]` - для хеширования паролей (на будущее)

---

### 2. Получение токена

**Endpoint**: `POST /api/v1/auth/login`

#### Запрос:
```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "administrator",
    "password": "Polito!@#$2024"
  }'
```

#### Ответ:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 86400,
  "message": "Успешная авторизация"
}
```

---

## 🔑 Использование токена

### Вариант 1: Swagger UI (Рекомендуется для тестирования)

1. Откройте http://localhost:8000/docs
2. Нажмите на **POST /api/v1/auth/login**
3. Нажмите "Try it out"
4. Введите:
   ```json
   {
     "username": "administrator",
     "password": "Polito!@#$2024"
   }
   ```
5. Нажмите "Execute"
6. Скопируйте значение `access_token` из ответа
7. Нажмите кнопку **"Authorize"** (замок вверху справа страницы)
8. Вставьте токен в формате: `Bearer {ваш_токен}`
9. Нажмите "Authorize"

Теперь все защищенные endpoints будут автоматически использовать этот токен!

---

### Вариант 2: curl / Postman

Добавьте заголовок Authorization к каждому запросу:

```bash
curl -X GET "http://localhost:8000/api/v1/admin/questions/" \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
```

---

### Вариант 3: JavaScript/Fetch

```javascript
// 1. Получить токен
const loginResponse = await fetch('http://localhost:8000/api/v1/auth/login', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    username: 'administrator',
    password: 'Polito!@#$2024'
  })
});

const { access_token } = await loginResponse.json();

// 2. Сохранить токен (например, в localStorage)
localStorage.setItem('access_token', access_token);

// 3. Использовать токен в запросах
const response = await fetch('http://localhost:8000/api/v1/admin/questions/', {
  headers: {
    'Authorization': `Bearer ${access_token}`
  }
});

const questions = await response.json();
```

---

### Вариант 4: Python requests

```python
import requests

# 1. Получить токен
login_response = requests.post(
    'http://localhost:8000/api/v1/auth/login',
    json={
        'username': 'administrator',
        'password': 'Polito!@#$2024'
    }
)

access_token = login_response.json()['access_token']

# 2. Использовать токен
headers = {
    'Authorization': f'Bearer {access_token}'
}

response = requests.get(
    'http://localhost:8000/api/v1/admin/questions/',
    headers=headers
)

questions = response.json()
print(questions)
```

---

## 🛡️ Защищенные Endpoints (требуют авторизации)

**Пока все админ endpoints работают без авторизации**. Чтобы защитить их, добавьте параметр `current_user` в функцию:

### Пример защищенного endpoint:

```python
from fastapi import APIRouter, Depends
from app.core.security import get_current_user

router = APIRouter()

@router.get("/protected")
async def protected_route(current_user: str = Depends(get_current_user)):
    """
    Этот endpoint требует авторизации!

    Без токена вернет 401 Unauthorized
    """
    return {
        "message": "Вы авторизованы!",
        "username": current_user
    }
```

---

## ⚠️ Ошибки авторизации

### 401 Unauthorized - Неверный токен

```json
{
  "detail": "Не удалось проверить учетные данные"
}
```

**Причины:**
- Токен не передан в заголовке
- Токен истек (прошло больше 24 часов)
- Токен поврежден или неверный

**Решение**: Получите новый токен через `/auth/login`

---

### 401 Unauthorized - Неверные учетные данные

```json
{
  "detail": "Неверное имя пользователя или пароль"
}
```

**Причины:**
- Неправильный логин или пароль

**Решение**: Проверьте учетные данные:
- Логин: `administrator`
- Пароль: `Polito!@#$2024`

---

## 🔧 Настройка

### Изменить срок действия токена

В файле `.env`:

```env
ACCESS_TOKEN_EXPIRE_MINUTES=60  # 1 час
# или
ACCESS_TOKEN_EXPIRE_MINUTES=10080  # 7 дней
```

### Изменить учетные данные

В файле `.env`:

```env
ADMIN_USERNAME=my_admin
ADMIN_PASSWORD=my_super_secret_password
```

### Изменить секретный ключ (ВАЖНО для production!)

В файле `.env`:

```env
SECRET_KEY=your-very-long-random-secret-key-here
```

**Важно**: В production используйте криптографически стойкий случайный ключ!

Сгенерировать можно так:
```python
import secrets
print(secrets.token_urlsafe(64))
```

---

## 📋 API Endpoints для аутентификации

### POST /api/v1/auth/login

Авторизация и получение JWT токена.

**Request:**
```json
{
  "username": "administrator",
  "password": "Polito!@#$2024"
}
```

**Response (200 OK):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 86400,
  "message": "Успешная авторизация"
}
```

**Response (401 Unauthorized):**
```json
{
  "detail": "Неверное имя пользователя или пароль"
}
```

---

## 🔒 Как защитить свой endpoint

Чтобы сделать endpoint доступным только авторизованным пользователям, добавьте dependency `get_current_user`:

```python
from fastapi import APIRouter, Depends
from app.core.security import get_current_user

router = APIRouter()

@router.get("/my-protected-endpoint")
async def my_endpoint(current_user: str = Depends(get_current_user)):
    """
    Этот endpoint требует токен!

    :param current_user: Автоматически извлекается из токена
    """
    return {
        "message": f"Привет, {current_user}!",
        "data": "Секретные данные"
    }
```

---

## 📝 Полный пример работы с аутентификацией

```python
import requests

BASE_URL = "http://localhost:8000/api/v1"

# 1. Авторизация
login_response = requests.post(
    f"{BASE_URL}/auth/login",
    json={
        "username": "administrator",
        "password": "Polito!@#$2024"
    }
)

if login_response.status_code != 200:
    print("Ошибка авторизации:", login_response.json())
    exit(1)

token = login_response.json()["access_token"]
print(f"✅ Токен получен: {token[:50]}...")

# 2. Заголовки с токеном
headers = {"Authorization": f"Bearer {token}"}

# 3. Работа с защищенными endpoints
questions = requests.get(f"{BASE_URL}/admin/questions/", headers=headers)
print(f"✅ Вопросы получены: {len(questions.json())} шт.")

faculties = requests.get(f"{BASE_URL}/admin/faculties/", headers=headers)
print(f"✅ Факультеты получены: {len(faculties.json())} шт.")

# 4. Создание нового вопроса (защищенный endpoint)
new_question = requests.post(
    f"{BASE_URL}/admin/questions/",
    headers=headers,
    json={
        "text": "Новый вопрос через API",
        "is_active": True
    }
)

if new_question.status_code == 201:
    print(f"✅ Вопрос создан: {new_question.json()['id']}")
```

---

## 🎯 Следующие шаги

1. ✅ Авторизация работает
2. ⏳ Защитите админ endpoints, добавив `Depends(get_current_user)` к нужным функциям
3. ⏳ Добавьте роли пользователей (admin, moderator, etc.) при необходимости
4. ⏳ Храните пароли в хешированном виде в БД (сейчас в config.py)
5. ⏳ Добавьте refresh tokens для автоматического обновления

---

## ❓ Часто задаваемые вопросы

**Q: Токен истек, что делать?**
A: Просто получите новый токен через `/auth/login`

**Q: Можно ли использовать токен с другого устройства?**
A: Да, токен независим от устройства. Главное - передавать его в заголовке.

**Q: Безопасно ли хранить токен в localStorage?**
A: Для внутренних админ панелей - да. Для публичных приложений лучше использовать httpOnly cookies.

**Q: Как выйти из системы?**
A: Просто удалите токен на клиенте. JWT токены нельзя отозвать на сервере (это их особенность), но они истекают автоматически через 24 часа.
