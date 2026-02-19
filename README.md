# 🎓 University Career Guidance System

Backend для платформы профориентационного тестирования университета на базе **FastAPI + PostgreSQL**.

## 🎯 Цель системы

Система помогает студентам определить наиболее подходящие факультеты на основе их ответов на профориентационные вопросы. Используется **Weighted Scoring Model** для расчета процентной совместимости с каждым факультетом.

## ✨ Основные возможности

- ✅ Сбор данных пользователя перед тестом (курс, пол, ФИО)
- ✅ Прохождение профориентационного теста (ответы 1-5)
- ✅ Weighted Scoring Model для расчета совместимости
- ✅ Определение Top-3 подходящих факультетов
- ✅ Админ-панель для психолога (управление вопросами и весами)
- ✅ Автоматическая документация API (Swagger/ReDoc)
- ✅ Валидация данных через Pydantic
- ✅ Миграции БД через Alembic

## 🛠 Технологический стек

- **Backend**: Python 3.11+ / FastAPI 0.109
- **База данных**: PostgreSQL 15+
- **ORM**: SQLAlchemy 2.0
- **Миграции**: Alembic
- **Валидация**: Pydantic 2.5
- **Админ-панель**: SQLAdmin
- **ASGI Server**: Uvicorn

## 📁 Структура проекта

```
D:/prof-test/
├── app/
│   ├── core/               # Конфигурация и настройки
│   │   ├── config.py       # Настройки приложения
│   │   ├── database.py     # Подключение к БД
│   │   └── dependencies.py # FastAPI dependencies
│   ├── models/             # SQLAlchemy модели
│   │   ├── faculty.py
│   │   ├── question.py
│   │   ├── question_faculty_weight.py  # КЛЮЧЕВАЯ таблица
│   │   ├── test_session.py
│   │   ├── user_answer.py
│   │   └── test_result.py
│   ├── schemas/            # Pydantic схемы
│   ├── crud/               # CRUD операции
│   ├── services/           # Бизнес-логика
│   │   ├── scoring_service.py  # Weighted Scoring Model
│   │   └── test_service.py     # Управление тестированием
│   ├── api/                # API endpoints
│   │   └── v1/endpoints/
│   ├── admin/              # SQLAdmin настройка
│   └── main.py             # Точка входа приложения
├── alembic/                # Миграции БД
├── scripts/                # Вспомогательные скрипты
│   └── init_db.py          # Инициализация БД
├── tests/                  # Тесты
├── .env                    # Переменные окружения
├── requirements.txt        # Зависимости
└── README.md
```

## 🚀 Быстрый старт

### 1. Установка зависимостей

```bash
# Активировать виртуальное окружение (если уже создано)
.venv\Scripts\activate  # Windows
# source .venv/bin/activate  # Linux/Mac

# Установить зависимости
pip install -r requirements.txt
```

### 2. Настройка базы данных PostgreSQL

Создайте базу данных PostgreSQL:

```sql
CREATE DATABASE proftest_db;
CREATE USER proftest_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE proftest_db TO proftest_user;
```

### 3. Настройка переменных окружения

Отредактируйте файл `.env`:

```env
POSTGRES_SERVER=localhost
POSTGRES_USER=proftest_user
POSTGRES_PASSWORD=your_password
POSTGRES_DB=proftest_db
POSTGRES_PORT=5432

ADMIN_SECRET_KEY=your_secret_key_here
```

### 4. Инициализация базы данных

**Вариант 1: Через Alembic (рекомендуется)**

```bash
# Создать первую миграцию
alembic revision --autogenerate -m "Initial migration"

# Применить миграции
alembic upgrade head

# Заполнить начальными данными
python -m scripts.init_db
```

**Вариант 2: Прямое создание таблиц**

```bash
# Создать таблицы и заполнить данными
python -m scripts.init_db
```

### 5. Запуск приложения

```bash
# Запуск с автоперезагрузкой (для разработки)
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Или через Python
python -m app.main
```

Приложение будет доступно по адресу: **http://localhost:8000**

## 📚 Документация API

После запуска приложения доступны:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Админ-панель**: http://localhost:8000/admin

## 🔑 API Endpoints

### Тестирование

#### 1. Начать тест

```http
POST /api/v1/test/start
Content-Type: application/json

{
  "course": 2,
  "gender": "male",
  "full_name": "Иванов Иван Иванович"
}
```

**Ответ:**
```json
{
  "session_id": 123,
  "total_questions": 10,
  "message": "Тестирование начато. Удачи!"
}
```

#### 2. Получить список вопросов

```http
GET /api/v1/questions/?active_only=true
```

**Ответ:**
```json
[
  {
    "id": 1,
    "text": "Мне нравится решать математические задачи",
    "is_active": true,
    "created_at": "2024-01-01T10:00:00"
  },
  ...
]
```

#### 3. Отправить ответ на вопрос

```http
POST /api/v1/test/answer
Content-Type: application/json

{
  "session_id": 123,
  "question_id": 1,
  "answer_value": 5
}
```

**Ответ:**
```json
{
  "message": "Ответ сохранен",
  "answers_count": 1,
  "total_questions": 10,
  "is_completed": false
}
```

#### 4. Завершить тест и получить результаты

```http
POST /api/v1/test/finish?session_id=123
```

**Ответ:**
```json
{
  "session_id": 123,
  "completed_at": "2024-01-01T10:15:00",
  "total_answers": 10,
  "top_faculties": [
    {
      "faculty_id": 1,
      "faculty_name": "Факультет информационных технологий",
      "faculty_description": "Программирование, AI, кибербезопасность",
      "score_raw": 87.5,
      "percentage": 62.4,
      "rank": 1
    },
    {
      "faculty_id": 5,
      "faculty_name": "Инженерный факультет",
      "faculty_description": "Машиностроение, робототехника",
      "score_raw": 65.3,
      "percentage": 24.8,
      "rank": 2
    },
    {
      "faculty_id": 2,
      "faculty_name": "Экономический факультет",
      "faculty_description": "Финансы, менеджмент",
      "score_raw": 42.1,
      "percentage": 12.8,
      "rank": 3
    }
  ],
  "message": "Тестирование успешно завершено!"
}
```

### Другие endpoints

```http
GET /api/v1/faculties/          # Список всех факультетов
GET /api/v1/faculties/{id}      # Информация о факультете
GET /health                     # Healthcheck
GET /health/db                  # Проверка подключения к БД
```

## 🧮 Weighted Scoring Model

### Алгоритм подсчета

1. **Сбор баллов**:
   ```
   Для каждого ответа:
     facultyScore += answer_value × weight
   ```

2. **Нормализация в проценты**:
   ```
   percentage = (facultyScore / maxPossibleScore) × 100
   ```

3. **Определение Top-3**:
   - Сортировка по `percentage` (DESC)
   - Возврат первых 3 факультетов

### Пример

Ответ пользователя на вопрос: **4**

Веса влияния:
- IT факультет: `2.0`
- Design факультет: `1.5`

Подсчет:
- IT: `4 × 2.0 = 8`
- Design: `4 × 1.5 = 6`

## 🔧 Админ-панель

Доступна по адресу: **http://localhost:8000/admin**

### Возможности для психолога:

1. **Управление факультетами**
   - Создание/редактирование/деактивация факультетов

2. **Управление вопросами**
   - Создание новых вопросов
   - Редактирование текста вопросов
   - Активация/деактивация вопросов

3. **Управление весами (КЛЮЧЕВОЕ)**
   - Настройка влияния каждого вопроса на каждый факультет
   - Значения от 0.0 (нет влияния) до 3.0 (очень сильное влияние)

4. **Просмотр статистики**
   - Сессии тестирования
   - Результаты тестов
   - Ответы пользователей

## 🗄️ База данных

### Схема

```
Faculties (Факультеты)
├── id
├── name
├── description
├── is_active
└── created_at

Questions (Вопросы)
├── id
├── text
├── is_active
└── created_at

QuestionFacultyWeights (КЛЮЧЕВАЯ ТАБЛИЦА)
├── id
├── question_id (FK)
├── faculty_id (FK)
└── weight (float)

TestSessions (Сессии тестирования)
├── id
├── full_name (nullable)
├── course (1-4)
├── gender
├── created_at
└── is_completed

UserAnswers (Ответы пользователей)
├── id
├── session_id (FK)
├── question_id (FK)
└── answer_value (1-5)

TestResults (Результаты)
├── id
├── session_id (FK)
├── faculty_id (FK)
├── score_raw
├── percentage
└── created_at
```

## 🧪 Тестирование

```bash
# Установить dev зависимости
pip install -r requirements-dev.txt

# Запустить тесты
pytest

# С покрытием кода
pytest --cov=app tests/
```

## 📝 Валидация

Система автоматически валидирует:

- ✅ `course` ∈ [1, 2, 3, 4]
- ✅ `answer_value` ∈ [1, 2, 3, 4, 5]
- ✅ Вопрос должен быть активен (`is_active=true`)
- ✅ Запрет повторного `finish` для одной сессии
- ✅ Ответы принадлежат данной сессии

## 🔄 Миграции БД

```bash
# Создать новую миграцию после изменения моделей
alembic revision --autogenerate -m "Description"

# Применить миграции
alembic upgrade head

# Откатить миграцию
alembic downgrade -1

# Посмотреть историю
alembic history
```

## 🐳 Docker (опционально)

```bash
# Запустить через Docker Compose
docker-compose up -d

# Остановить
docker-compose down
```

## 📊 Примеры использования

### Полный цикл тестирования

```python
import requests

BASE_URL = "http://localhost:8000/api/v1"

# 1. Начать тест
response = requests.post(f"{BASE_URL}/test/start", json={
    "course": 2,
    "gender": "male",
    "full_name": "Иванов Иван"
})
session_id = response.json()["session_id"]

# 2. Получить вопросы
questions = requests.get(f"{BASE_URL}/questions/").json()

# 3. Отправить ответы
for question in questions:
    requests.post(f"{BASE_URL}/test/answer", json={
        "session_id": session_id,
        "question_id": question["id"],
        "answer_value": 4  # Ваш ответ 1-5
    })

# 4. Завершить тест
result = requests.post(f"{BASE_URL}/test/finish?session_id={session_id}")
print(result.json()["top_faculties"])
```

## 🤝 Участие в разработке

1. Fork репозитория
2. Создайте ветку (`git checkout -b feature/amazing-feature`)
3. Commit изменений (`git commit -m 'Add amazing feature'`)
4. Push в ветку (`git push origin feature/amazing-feature`)
5. Создайте Pull Request

## 📄 Лицензия

MIT License

## 👨‍💻 Автор

Разработано для университета с использованием современного стека технологий.

---

**Версия**: 1.0.0
**Дата**: 2024

🎓 Удачи в профориентации!
