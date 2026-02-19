# 🎓 University Career Guidance System - MongoDB Edition

Backend для платформы профориентационного тестирования на базе **FastAPI + MongoDB**.

## 🎯 Почему MongoDB?

- ✅ **Простое подключение**: Один connection string и готово
- ✅ **Облачное решение**: MongoDB Atlas бесплатно (512 MB)
- ✅ **Нет миграций**: Схема создается автоматически
- ✅ **Быстрый старт**: От установки до работы за 5 минут
- ✅ **Гибкость**: NoSQL позволяет легко изменять структуру

## ⚡ Быстрый старт (5 минут)

### 1. MongoDB Atlas (бесплатно!)

1. Зарегистрируйтесь: https://www.mongodb.com/cloud/atlas/register
2. Создайте кластер (FREE M0)
3. Получите connection string
4. Обновите `.env`:

```env
MONGODB_URL=mongodb+srv://username:password@cluster.mongodb.net/
MONGODB_DB_NAME=proftest_db
```

### 2. Установка и запуск

```bash
# Активировать окружение
.venv\Scripts\activate

# Создать данные
python -m scripts.init_db

# Запустить
uvicorn app.main:app --reload
```

**Готово!** Откройте http://localhost:8000/docs

---

## 📦 Технологический стек

| Компонент | Технология | Версия |
|-----------|-----------|--------|
| Backend Framework | FastAPI | 0.109.0 |
| База данных | MongoDB | Atlas/Local |
| ODM | Beanie | 1.24.0 |
| Async Driver | Motor | 3.3.2 |
| Валидация | Pydantic | 2.5.3 |
| ASGI Server | Uvicorn | 0.27.0 |

---

## 🗂 Структура MongoDB

### Коллекции (Collections)

```
proftest_db/
├── faculties                    # Факультеты
├── questions                    # Вопросы теста
├── question_faculty_weights     # ⭐ Веса влияния (ключевая!)
├── test_sessions                # Сессии прохождения
├── user_answers                 # Ответы пользователей
└── test_results                 # Результаты тестов
```

### Пример документа (Faculty)

```json
{
  "_id": ObjectId("65a1b2c3d4e5f6g7h8i9j0k1"),
  "name": "Факультет информационных технологий",
  "description": "Программирование, AI, кибербезопасность",
  "is_active": true,
  "created_at": ISODate("2024-01-15T10:00:00Z")
}
```

---

## 🚀 API Endpoints

### Тестирование

```http
POST /api/v1/test/start
POST /api/v1/test/answer
POST /api/v1/test/finish
```

### Вспомогательные

```http
GET /api/v1/questions/    # Список вопросов
GET /api/v1/faculties/    # Список факультетов
GET /health               # Healthcheck
GET /health/db           # Проверка MongoDB
```

---

## 🧮 Weighted Scoring Model

### Алгоритм

```python
# 1. Для каждого ответа:
facultyScore += answer_value × weight

# 2. Нормализация:
percentage = (facultyScore / maxPossibleScore) × 100

# 3. Сортировка и Top-3
```

### Пример весов

```json
{
  "question_id": "65a...",  // "Люблю программировать"
  "faculty_id": "65b...",   // IT факультет
  "weight": 3.0             // Максимальное влияние
}
```

---

## 📚 Документация

После запуска доступна:

- **Swagger UI**: http://localhost:8000/docs 📖
- **ReDoc**: http://localhost:8000/redoc 📘

### Swagger UI - интерактивное тестирование

1. Откройте `/docs`
2. Попробуйте каждый endpoint
3. Все данные автоматически валидируются
4. Удобная документация всех моделей

---

## 🔧 Настройка весов

### Через MongoDB Atlas/Compass

Коллекция `question_faculty_weights`:

```json
{
  "question_id": "ID_вопроса",
  "faculty_id": "ID_факультета",
  "weight": 2.5  // 0.0 - 3.0
}
```

### Логика весов

- **3.0** - Очень сильное влияние (вопрос напрямую связан с факультетом)
- **2.0** - Сильное влияние
- **1.0** - Среднее влияние
- **0.5** - Слабое влияние
- **0.0** - Нет влияния

---

## 📊 Пример работы

### Запрос

```json
POST /api/v1/test/start
{
  "course": 2,
  "gender": "male",
  "full_name": "Иван Иванов"
}
```

### Ответ

```json
{
  "session_id": "65a1b2c3d4e5f6g7h8i9j0k1",
  "total_questions": 10,
  "message": "Тестирование начато. Удачи!"
}
```

### Результаты

```json
POST /api/v1/test/finish?session_id=...

{
  "top_faculties": [
    {
      "faculty_name": "Факультет информационных технологий",
      "percentage": 68.5,
      "rank": 1
    },
    {
      "faculty_name": "Инженерный факультет",
      "percentage": 21.3,
      "rank": 2
    },
    {
      "faculty_name": "Экономический факультет",
      "percentage": 10.2,
      "rank": 3
    }
  ]
}
```

---

## 🌐 Деплой

### MongoDB Atlas + Railway/Render

1. **MongoDB**: Уже в облаке (Atlas)
2. **Backend**:
   - Railway.app (бесплатно)
   - Render.com (бесплатно)
   - Vercel (serverless)

### Переменные окружения

```env
MONGODB_URL=mongodb+srv://...
MONGODB_DB_NAME=proftest_db
```

---

## 🎨 Преимущества над PostgreSQL

| Критерий | MongoDB | PostgreSQL |
|----------|---------|------------|
| Установка | Не нужна (Atlas) | Нужна локально |
| Подключение | Connection string | Host/Port/User/Pass |
| Миграции | Не нужны | Alembic |
| Схема | Гибкая (NoSQL) | Жесткая (SQL) |
| Облачное решение | Atlas (бесплатно) | Сложнее настроить |
| Для прототипа | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ |

---

## 🔄 Отличия от PostgreSQL версии

### Что изменилось

1. **База данных**: PostgreSQL → MongoDB
2. **ORM/ODM**: SQLAlchemy → Beanie
3. **ID**: Integer → String (ObjectId)
4. **Миграции**: Alembic → Не нужны
5. **Админ-панель**: SQLAdmin → Можно добавить custom endpoints

### Что осталось

- ✅ Та же логика Weighted Scoring Model
- ✅ Те же API endpoints
- ✅ Та же валидация (Pydantic)
- ✅ Swagger документация
- ✅ Структура проекта

---

## 📁 Структура проекта

```
D:/prof-test/
├── app/
│   ├── main.py                  # FastAPI приложение
│   ├── core/
│   │   ├── config.py            # MongoDB settings
│   │   └── database.py          # Beanie + Motor
│   ├── models/                  # Beanie документы
│   │   ├── faculty.py
│   │   ├── question.py
│   │   ├── question_faculty_weight.py  # ⭐ Ключевая модель
│   │   └── ...
│   ├── schemas/                 # Pydantic схемы
│   ├── services/
│   │   ├── scoring_service.py   # Weighted Scoring
│   │   └── test_service.py
│   └── api/v1/endpoints/
│       ├── test.py
│       ├── faculties.py
│       └── questions.py
├── scripts/
│   └── init_db.py               # Инициализация MongoDB
├── requirements.txt             # MongoDB зависимости
└── README_MONGODB.md            # Этот файл
```

---

## 🧪 Тестирование

```python
# test_mongodb.py
import requests

BASE_URL = "http://localhost:8000/api/v1"

# 1. Начать тест
response = requests.post(f"{BASE_URL}/test/start", json={
    "course": 2,
    "gender": "male"
})
session_id = response.json()["session_id"]

# 2. Получить вопросы
questions = requests.get(f"{BASE_URL}/questions/").json()

# 3. Ответить на вопросы
for q in questions:
    requests.post(f"{BASE_URL}/test/answer", json={
        "session_id": session_id,
        "question_id": q["id"],
        "answer_value": 5
    })

# 4. Получить результаты
result = requests.post(
    f"{BASE_URL}/test/finish?session_id={session_id}"
).json()

print(result["top_faculties"])
```

---

## 🎓 Начальные данные

После `python -m scripts.init_db`:

- **5 факультетов**: IT, Экономика, Право, Медицина, Инженерия
- **10 вопросов**: Профориентационные вопросы
- **50 весов**: По 10 весов для каждого факультета (2 вопроса × 5 факультетов)

---

## ❓ FAQ

### Нужна ли установка MongoDB?

**Нет!** Используйте MongoDB Atlas (облачная, бесплатная).

### Как просмотреть данные?

- MongoDB Atlas → Browse Collections
- MongoDB Compass (desktop app)
- Через API endpoints

### Можно ли использовать локальную MongoDB?

Да! Измените в `.env`:
```env
MONGODB_URL=mongodb://localhost:27017
```

### Как добавить новый факультет?

Через MongoDB Atlas/Compass или создайте admin endpoint.

---

## 📈 Масштабирование

MongoDB Atlas автоматически:
- ✅ Резервное копирование
- ✅ Масштабирование
- ✅ Мониторинг
- ✅ Безопасность

---

## 🤝 Вклад

Проект готов к расширению:

- [ ] Admin endpoints для управления данными
- [ ] Аутентификация (JWT)
- [ ] Экспорт результатов в PDF
- [ ] Аналитика и статистика
- [ ] Email уведомления

---

## 📄 Лицензия

MIT License

---

**Версия**: 2.0.0 (MongoDB Edition)
**Дата**: 2024

🎓 Удачи в профориентации!

📚 **Документация**: [QUICKSTART_MONGODB.md](./QUICKSTART_MONGODB.md)
