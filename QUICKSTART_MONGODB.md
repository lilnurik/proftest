# 🚀 Быстрый старт с MongoDB

## ⚡ Преимущества MongoDB версии

- ✅ **Не нужна установка**: Используйте облачный MongoDB Atlas (бесплатно!)
- ✅ **Подключение по ссылке**: Один connection string и всё работает
- ✅ **Быстрый старт**: Нет миграций, нет сложной настройки
- ✅ **Гибкая схема**: NoSQL база данных

---

## Вариант 1: MongoDB Atlas (Облачная БД) - РЕКОМЕНДУЕТСЯ

### 1. Создайте бесплатный аккаунт MongoDB Atlas

Перейдите на https://www.mongodb.com/cloud/atlas/register

1. Зарегистрируйтесь (бесплатно)
2. Создайте новый **Cluster** (выберите FREE tier - M0)
3. Выберите регион ближе к вам (например, AWS Frankfurt)
4. Дождитесь создания кластера (~3-5 минут)

### 2. Получите connection string

1. Нажмите **Connect** на вашем кластере
2. Выберите **Drivers**
3. Выберите **Python** и версию **3.6+**
4. Скопируйте connection string, например:
   ```
   mongodb+srv://username:password@cluster0.xxxxx.mongodb.net/?retryWrites=true&w=majority
   ```

### 3. Настройте .env

Откройте файл `.env` и измените MONGODB_URL:

```env
# MongoDB Atlas (облачная)
MONGODB_URL=mongodb+srv://username:password@cluster0.xxxxx.mongodb.net/?retryWrites=true&w=majority
MONGODB_DB_NAME=proftest_db
```

**Важно**: Замените `username` и `password` на ваши реальные данные!

### 4. Разрешите IP адрес

В MongoDB Atlas:
1. Перейдите в **Network Access**
2. Нажмите **Add IP Address**
3. Выберите **Allow Access from Anywhere** (для разработки)
   - Или добавьте свой IP адрес

### 5. Инициализируйте базу данных

```bash
# Активируйте виртуальное окружение
.venv\Scripts\activate

# Создайте данные в MongoDB
python -m scripts.init_db
```

### 6. Запустите приложение

```bash
uvicorn app.main:app --reload
```

**Готово!** Откройте:
- 📚 **Swagger UI**: http://localhost:8000/docs
- 🌐 **API**: http://localhost:8000

---

## Вариант 2: Локальная MongoDB

### 1. Установите MongoDB Community Edition

Скачайте с https://www.mongodb.com/try/download/community

Или используйте Docker:

```bash
docker run -d -p 27017:27017 --name mongodb mongo:latest
```

### 2. Настройте .env

```env
# Локальная MongoDB
MONGODB_URL=mongodb://localhost:27017
MONGODB_DB_NAME=proftest_db
```

### 3. Инициализируйте базу данных

```bash
.venv\Scripts\activate
python -m scripts.init_db
```

### 4. Запустите приложение

```bash
uvicorn app.main:app --reload
```

---

## 🎯 Тестирование API через Swagger UI

### 1. Откройте Swagger UI

http://localhost:8000/docs

### 2. Пройдите полный тест

#### Шаг 1: Начать тест

1. Разверните **POST /api/v1/test/start**
2. Нажмите **Try it out**
3. Введите данные:
```json
{
  "course": 2,
  "gender": "male",
  "full_name": "Иван Тестов"
}
```
4. Нажмите **Execute**
5. **Скопируйте `session_id`** из ответа (например: `"65a1b2c3d4e5f6g7h8i9j0k1"`)

#### Шаг 2: Получить вопросы

1. Разверните **GET /api/v1/questions/**
2. Нажмите **Try it out**
3. Нажмите **Execute**
4. Вы увидите 10 вопросов с их ID

#### Шаг 3: Отправить ответы

Для каждого вопроса:

1. Разверните **POST /api/v1/test/answer**
2. Нажмите **Try it out**
3. Введите:
```json
{
  "session_id": "65a1b2c3d4e5f6g7h8i9j0k1",
  "question_id": "65a1b2c3d4e5f6g7h8i9j0k2",
  "answer_value": 5
}
```
4. Нажмите **Execute**
5. Повторите для всех 10 вопросов (меняя `question_id` и `answer_value`)

#### Шаг 4: Завершить тест и получить результаты

1. Разверните **POST /api/v1/test/finish**
2. Нажмите **Try it out**
3. Введите ваш `session_id`
4. Нажмите **Execute**

**Результат:**
```json
{
  "session_id": "65a1b2c3d4e5f6g7h8i9j0k1",
  "completed_at": "2024-01-15T10:30:00",
  "total_answers": 10,
  "top_faculties": [
    {
      "faculty_id": "...",
      "faculty_name": "Факультет информационных технологий",
      "faculty_description": "Программирование, AI, кибербезопасность",
      "score_raw": 87.5,
      "percentage": 68.2,
      "rank": 1
    },
    ...
  ],
  "message": "Тестирование успешно завершено!"
}
```

---

## 🐍 Тестирование через Python скрипт

Создайте файл `test_mongodb.py`:

```python
import requests
import json

BASE_URL = "http://localhost:8000/api/v1"

def test_api():
    # 1. Начать тест
    print("1️⃣  Начинаем тест...")
    response = requests.post(f"{BASE_URL}/test/start", json={
        "course": 2,
        "gender": "male",
        "full_name": "Тестовый Пользователь MongoDB"
    })
    data = response.json()
    session_id = data["session_id"]
    print(f"✅ Session ID: {session_id}\n")

    # 2. Получить вопросы
    print("2️⃣  Получаем вопросы...")
    questions = requests.get(f"{BASE_URL}/questions/").json()
    print(f"✅ Получено {len(questions)} вопросов\n")

    # 3. Отправить ответы
    print("3️⃣  Отправляем ответы...")
    for i, question in enumerate(questions, 1):
        answer_value = (i % 3) + 3  # 3, 4, или 5

        response = requests.post(f"{BASE_URL}/test/answer", json={
            "session_id": session_id,
            "question_id": question["id"],
            "answer_value": answer_value
        })
        print(f"   Вопрос {i}/{len(questions)}: ответ={answer_value}")

    # 4. Завершить тест
    print("\n4️⃣  Завершаем тест...")
    response = requests.post(f"{BASE_URL}/test/finish?session_id={session_id}")
    result = response.json()

    print(f"\n{'='*60}")
    print("🎓 РЕЗУЛЬТАТЫ")
    print(f"{'='*60}\n")

    for faculty in result["top_faculties"]:
        print(f"{faculty['rank']}. {faculty['faculty_name']}")
        print(f"   Совместимость: {faculty['percentage']:.1f}%")
        print()

if __name__ == "__main__":
    test_api()
```

Запустите:
```bash
pip install requests
python test_mongodb.py
```

---

## 🔍 Просмотр данных в MongoDB

### Через MongoDB Atlas (веб-интерфейс)

1. Откройте MongoDB Atlas
2. Перейдите в **Browse Collections**
3. Выберите базу `proftest_db`
4. Просмотрите коллекции:
   - `faculties` - факультеты
   - `questions` - вопросы
   - `question_faculty_weights` - веса
   - `test_sessions` - сессии
   - `user_answers` - ответы
   - `test_results` - результаты

### Через MongoDB Compass (десктоп приложение)

1. Скачайте MongoDB Compass: https://www.mongodb.com/products/compass
2. Подключитесь, используя ваш connection string
3. Изучайте данные визуально

---

## 📊 Структура данных MongoDB

### Коллекция: faculties
```json
{
  "_id": ObjectId("65a1b2c3d4e5f6g7h8i9j0k1"),
  "name": "Факультет информационных технологий",
  "description": "Программирование, AI, кибербезопасность",
  "is_active": true,
  "created_at": "2024-01-15T10:00:00Z"
}
```

### Коллекция: question_faculty_weights (КЛЮЧЕВАЯ)
```json
{
  "_id": ObjectId("..."),
  "question_id": "65a1b2c3d4e5f6g7h8i9j0k2",
  "faculty_id": "65a1b2c3d4e5f6g7h8i9j0k1",
  "weight": 2.5
}
```

---

## ❓ Частые вопросы

### Как сбросить все данные?

```bash
python -m scripts.init_db
```

Скрипт автоматически очистит и пересоздаст данные.

### Ошибка "No module named 'motor'"

```bash
pip install -r requirements.txt
```

### Ошибка подключения к MongoDB Atlas

1. Проверьте connection string (правильный пароль?)
2. Проверьте IP whitelist в Network Access
3. Проверьте, что кластер запущен

### Как изменить веса вопросов?

Два способа:

1. **Через MongoDB Atlas/Compass**: Измените документы в коллекции `question_faculty_weights`
2. **Через API**: Создайте endpoint для админа (см. документацию)

---

## 🎉 Готово!

Теперь у вас работает backend с MongoDB!

**Преимущества:**
- ✅ Нет сложной настройки БД
- ✅ Работает из коробки с MongoDB Atlas
- ✅ Легко масштабируется
- ✅ Гибкая схема данных

**Следующие шаги:**
1. Протестируйте API через Swagger
2. Интегрируйте с фронтендом
3. Настройте веса для ваших вопросов
4. Деплой на production (MongoDB Atlas + Vercel/Railway)
