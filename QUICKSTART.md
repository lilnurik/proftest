# 🚀 Быстрый старт

## Вариант 1: С PostgreSQL (Production)

### 1. Установите PostgreSQL

Скачайте и установите PostgreSQL 15+: https://www.postgresql.org/download/

### 2. Создайте базу данных

Откройте **pgAdmin** или **psql** и выполните:

```sql
CREATE DATABASE proftest_db;
CREATE USER proftest_user WITH PASSWORD 'mypassword123';
GRANT ALL PRIVILEGES ON DATABASE proftest_db TO proftest_user;
```

### 3. Настройте .env

Отредактируйте файл `.env`:

```env
POSTGRES_SERVER=localhost
POSTGRES_USER=proftest_user
POSTGRES_PASSWORD=mypassword123
POSTGRES_DB=proftest_db
POSTGRES_PORT=5432

ADMIN_SECRET_KEY=my_super_secret_key_change_this
```

### 4. Инициализируйте базу данных

```bash
# Активируйте виртуальное окружение
.venv\Scripts\activate

# Создайте таблицы и заполните данными
python -m scripts.init_db
```

### 5. Запустите приложение

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Откройте браузер:
- **Swagger UI**: http://localhost:8000/docs
- **Админ-панель**: http://localhost:8000/admin

---

## Вариант 2: С SQLite (Для быстрого тестирования)

### 1. Измените настройки в `app/core/config.py`

Замените метод `DATABASE_URL` на:

```python
@property
def DATABASE_URL(self) -> str:
    """Формирование URL подключения"""
    # Для SQLite (раскомментируйте эту строку)
    return "sqlite:///./proftest.db"

    # Для PostgreSQL (закомментируйте эти строки)
    # return (
    #     f"postgresql+psycopg2://{self.POSTGRES_USER}:"
    #     f"{self.POSTGRES_PASSWORD}@{self.POSTGRES_SERVER}:"
    #     f"{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
    # )
```

### 2. Инициализируйте базу данных

```bash
.venv\Scripts\activate
python -m scripts.init_db
```

### 3. Запустите приложение

```bash
uvicorn app.main:app --reload
```

---

## 🎯 Тестирование API

### Через Swagger UI (Рекомендуется)

1. Откройте http://localhost:8000/docs
2. Разверните **Testing** секцию
3. Попробуйте endpoints:
   - `POST /api/v1/test/start`
   - `GET /api/v1/questions/`
   - `POST /api/v1/test/answer`
   - `POST /api/v1/test/finish`

### Через curl

```bash
# 1. Начать тест
curl -X POST "http://localhost:8000/api/v1/test/start" \
  -H "Content-Type: application/json" \
  -d '{"course": 2, "gender": "male", "full_name": "Иван Иванов"}'

# Вы получите session_id, например: {"session_id": 1, ...}

# 2. Получить вопросы
curl "http://localhost:8000/api/v1/questions/"

# 3. Отправить ответ
curl -X POST "http://localhost:8000/api/v1/test/answer" \
  -H "Content-Type: application/json" \
  -d '{"session_id": 1, "question_id": 1, "answer_value": 5}'

# Повторите для всех вопросов (question_id от 1 до 10)

# 4. Завершить тест
curl -X POST "http://localhost:8000/api/v1/test/finish?session_id=1"
```

---

## 🔧 Админ-панель

1. Откройте http://localhost:8000/admin
2. Вы увидите:
   - **Факультеты** - управление списком факультетов
   - **Вопросы** - создание и редактирование вопросов
   - **Веса вопросов** - настройка влияния вопросов на факультеты (КЛЮЧЕВОЕ!)
   - **Сессии тестирования** - просмотр прохождений
   - **Результаты тестов** - статистика

### Как настроить веса:

1. Перейдите в **Веса вопросов**
2. Нажмите **Create**
3. Выберите:
   - **Question ID** (вопрос)
   - **Faculty ID** (факультет)
   - **Weight** (вес влияния: 0.0 - 3.0)

**Пример:**
- Вопрос: "Мне нравится программировать"
- Факультет: IT
- Weight: 3.0 (максимальное влияние)

---

## 📊 Пример полного теста

### Python скрипт

Создайте файл `test_api.py`:

```python
import requests
import json

BASE_URL = "http://localhost:8000/api/v1"

def run_test():
    # 1. Начать тест
    print("1️⃣  Начинаем тест...")
    response = requests.post(f"{BASE_URL}/test/start", json={
        "course": 2,
        "gender": "male",
        "full_name": "Тестовый Пользователь"
    })
    data = response.json()
    session_id = data["session_id"]
    print(f"✅ Session ID: {session_id}")
    print(f"   Всего вопросов: {data['total_questions']}\n")

    # 2. Получить вопросы
    print("2️⃣  Получаем вопросы...")
    questions = requests.get(f"{BASE_URL}/questions/").json()
    print(f"✅ Получено {len(questions)} вопросов\n")

    # 3. Отправить ответы
    print("3️⃣  Отправляем ответы...")
    for i, question in enumerate(questions, 1):
        # Случайные ответы от 3 до 5
        answer_value = (i % 3) + 3  # 3, 4, или 5

        response = requests.post(f"{BASE_URL}/test/answer", json={
            "session_id": session_id,
            "question_id": question["id"],
            "answer_value": answer_value
        })

        result = response.json()
        print(f"   Вопрос {i}/{len(questions)}: ответ={answer_value} "
              f"(прогресс: {result['answers_count']}/{result['total_questions']})")

    print()

    # 4. Завершить тест
    print("4️⃣  Завершаем тест и получаем результаты...")
    response = requests.post(f"{BASE_URL}/test/finish?session_id={session_id}")
    result = response.json()

    print(f"\n{'='*60}")
    print("🎓 РЕЗУЛЬТАТЫ ПРОФОРИЕНТАЦИОННОГО ТЕСТА")
    print(f"{'='*60}\n")

    for faculty in result["top_faculties"]:
        print(f"{faculty['rank']}. {faculty['faculty_name']}")
        print(f"   Совместимость: {faculty['percentage']:.1f}%")
        print(f"   {faculty['faculty_description']}")
        print()

if __name__ == "__main__":
    run_test()
```

Запустите:
```bash
python test_api.py
```

---

## ❓ Проблемы?

### Ошибка подключения к PostgreSQL

```
sqlalchemy.exc.OperationalError: (psycopg2.OperationalError) connection to server failed
```

**Решение:**
- Убедитесь, что PostgreSQL запущен
- Проверьте логин/пароль в `.env`
- Или используйте SQLite (см. Вариант 2)

### Ошибка "No module named 'app'"

**Решение:**
```bash
# Убедитесь, что находитесь в корне проекта
cd D:\prof-test

# Активируйте виртуальное окружение
.venv\Scripts\activate
```

### Port 8000 занят

**Решение:**
```bash
# Используйте другой порт
uvicorn app.main:app --reload --port 8001
```

---

## 🎉 Готово!

Теперь у вас работает полноценный backend для профориентационного тестирования!

**Следующие шаги:**
1. Протестируйте API через Swagger UI
2. Настройте веса в админ-панели
3. Интегрируйте с фронтендом (React/Vue/Angular)
