"""
Скрипт для первоначального наполнения MongoDB базы данных

Создает:
- Факультеты
- Тестовые вопросы
- Веса для вопросов

Запуск: python -m scripts.init_db
"""
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from beanie import init_beanie

from app.core.config import settings
from app.models.faculty import Faculty
from app.models.question import Question
from app.models.question_faculty_weight import QuestionFacultyWeight


async def init_db():
    """Инициализация базы данных"""

    print("=" * 60)
    print("🚀 ИНИЦИАЛИЗАЦИЯ MONGODB БАЗЫ ДАННЫХ")
    print("=" * 60)

    # Подключение к MongoDB
    print(f"\n📦 Подключение к MongoDB: {settings.MONGODB_URL}")
    client = AsyncIOMotorClient(settings.MONGODB_URL)

    # Инициализация Beanie
    await init_beanie(
        database=client[settings.MONGODB_DB_NAME],
        document_models=[
            Faculty,
            Question,
            QuestionFacultyWeight
        ]
    )
    print(f"✅ Подключено к базе: {settings.MONGODB_DB_NAME}")

    # Очистка существующих данных (опционально)
    print("\n🗑️  Очистка существующих данных...")
    await Faculty.delete_all()
    await Question.delete_all()
    await QuestionFacultyWeight.delete_all()
    print("✅ Данные очищены")

    # Создание факультетов
    print("\n🎓 Создание факультетов...")
    faculties_data = [
        Faculty(
            name="Факультет информационных технологий",
            description="Программирование, искусственный интеллект, кибербезопасность, data science",
            is_active=True
        ),
        Faculty(
            name="Экономический факультет",
            description="Финансы, бухгалтерский учет, менеджмент, маркетинг",
            is_active=True
        ),
        Faculty(
            name="Юридический факультет",
            description="Правоведение, международное право, криминалистика",
            is_active=True
        ),
        Faculty(
            name="Медицинский факультет",
            description="Лечебное дело, педиатрия, стоматология",
            is_active=True
        ),
        Faculty(
            name="Инженерный факультет",
            description="Машиностроение, электротехника, робототехника",
            is_active=True
        ),
    ]

    faculties = []
    for faculty_data in faculties_data:
        await faculty_data.insert()
        faculties.append(faculty_data)

    print(f"✅ Создано {len(faculties)} факультетов")

    # Создание вопросов
    print("\n❓ Создание вопросов...")
    questions_data = [
        Question(
            text="Мне нравится решать математические задачи и работать с числами",
            is_active=True
        ),
        Question(
            text="Я предпочитаю работу, связанную с помощью людям и заботой о них",
            is_active=True
        ),
        Question(
            text="Мне интересно изучать законы и правовые нормы",
            is_active=True
        ),
        Question(
            text="Я люблю программировать и создавать компьютерные программы",
            is_active=True
        ),
        Question(
            text="Мне нравится анализировать финансовые данные и составлять бюджеты",
            is_active=True
        ),
        Question(
            text="Я хочу работать с техникой и механизмами",
            is_active=True
        ),
        Question(
            text="Мне интересны биология и химия",
            is_active=True
        ),
        Question(
            text="Я предпочитаю работу, требующую логического мышления",
            is_active=True
        ),
        Question(
            text="Мне нравится общаться с людьми и убеждать их",
            is_active=True
        ),
        Question(
            text="Я готов долго изучать сложные теоретические материалы",
            is_active=True
        ),
    ]

    questions = []
    for question_data in questions_data:
        await question_data.insert()
        questions.append(question_data)

    print(f"✅ Создано {len(questions)} вопросов")

    # Создание весов
    print("\n⚖️  Создание весов вопросов...")

    # Получаем факультеты по именам
    it_fac = next(f for f in faculties if "информационных" in f.name.lower())
    econ_fac = next(f for f in faculties if "экономический" in f.name.lower())
    law_fac = next(f for f in faculties if "юридический" in f.name.lower())
    med_fac = next(f for f in faculties if "медицинский" in f.name.lower())
    eng_fac = next(f for f in faculties if "инженерный" in f.name.lower())

    weights_data = []

    # Вопрос 1: "Мне нравится решать математические задачи"
    weights_data.extend([
        QuestionFacultyWeight(question_id=str(questions[0].id), faculty_id=str(it_fac.id), weight=2.5),
        QuestionFacultyWeight(question_id=str(questions[0].id), faculty_id=str(econ_fac.id), weight=1.8),
        QuestionFacultyWeight(question_id=str(questions[0].id), faculty_id=str(eng_fac.id), weight=2.2),
        QuestionFacultyWeight(question_id=str(questions[0].id), faculty_id=str(law_fac.id), weight=0.5),
        QuestionFacultyWeight(question_id=str(questions[0].id), faculty_id=str(med_fac.id), weight=1.0),
    ])

    # Вопрос 2: "Я предпочитаю работу, связанную с помощью людям"
    weights_data.extend([
        QuestionFacultyWeight(question_id=str(questions[1].id), faculty_id=str(med_fac.id), weight=3.0),
        QuestionFacultyWeight(question_id=str(questions[1].id), faculty_id=str(law_fac.id), weight=1.5),
        QuestionFacultyWeight(question_id=str(questions[1].id), faculty_id=str(econ_fac.id), weight=1.2),
        QuestionFacultyWeight(question_id=str(questions[1].id), faculty_id=str(it_fac.id), weight=0.5),
        QuestionFacultyWeight(question_id=str(questions[1].id), faculty_id=str(eng_fac.id), weight=0.3),
    ])

    # Вопрос 3: "Мне интересно изучать законы"
    weights_data.extend([
        QuestionFacultyWeight(question_id=str(questions[2].id), faculty_id=str(law_fac.id), weight=3.0),
        QuestionFacultyWeight(question_id=str(questions[2].id), faculty_id=str(econ_fac.id), weight=1.0),
        QuestionFacultyWeight(question_id=str(questions[2].id), faculty_id=str(it_fac.id), weight=0.3),
        QuestionFacultyWeight(question_id=str(questions[2].id), faculty_id=str(med_fac.id), weight=0.5),
        QuestionFacultyWeight(question_id=str(questions[2].id), faculty_id=str(eng_fac.id), weight=0.2),
    ])

    # Вопрос 4: "Я люблю программировать"
    weights_data.extend([
        QuestionFacultyWeight(question_id=str(questions[3].id), faculty_id=str(it_fac.id), weight=3.0),
        QuestionFacultyWeight(question_id=str(questions[3].id), faculty_id=str(eng_fac.id), weight=1.5),
        QuestionFacultyWeight(question_id=str(questions[3].id), faculty_id=str(econ_fac.id), weight=0.8),
        QuestionFacultyWeight(question_id=str(questions[3].id), faculty_id=str(law_fac.id), weight=0.2),
        QuestionFacultyWeight(question_id=str(questions[3].id), faculty_id=str(med_fac.id), weight=0.3),
    ])

    # Вопрос 5: "Мне нравится анализировать финансовые данные"
    weights_data.extend([
        QuestionFacultyWeight(question_id=str(questions[4].id), faculty_id=str(econ_fac.id), weight=3.0),
        QuestionFacultyWeight(question_id=str(questions[4].id), faculty_id=str(it_fac.id), weight=1.5),
        QuestionFacultyWeight(question_id=str(questions[4].id), faculty_id=str(law_fac.id), weight=0.8),
        QuestionFacultyWeight(question_id=str(questions[4].id), faculty_id=str(eng_fac.id), weight=0.5),
        QuestionFacultyWeight(question_id=str(questions[4].id), faculty_id=str(med_fac.id), weight=0.3),
    ])

    # Вопрос 6: "Я хочу работать с техникой"
    weights_data.extend([
        QuestionFacultyWeight(question_id=str(questions[5].id), faculty_id=str(eng_fac.id), weight=3.0),
        QuestionFacultyWeight(question_id=str(questions[5].id), faculty_id=str(it_fac.id), weight=2.0),
        QuestionFacultyWeight(question_id=str(questions[5].id), faculty_id=str(med_fac.id), weight=1.0),
        QuestionFacultyWeight(question_id=str(questions[5].id), faculty_id=str(econ_fac.id), weight=0.3),
        QuestionFacultyWeight(question_id=str(questions[5].id), faculty_id=str(law_fac.id), weight=0.2),
    ])

    # Вопрос 7: "Мне интересны биология и химия"
    weights_data.extend([
        QuestionFacultyWeight(question_id=str(questions[6].id), faculty_id=str(med_fac.id), weight=3.0),
        QuestionFacultyWeight(question_id=str(questions[6].id), faculty_id=str(eng_fac.id), weight=0.8),
        QuestionFacultyWeight(question_id=str(questions[6].id), faculty_id=str(it_fac.id), weight=0.5),
        QuestionFacultyWeight(question_id=str(questions[6].id), faculty_id=str(econ_fac.id), weight=0.2),
        QuestionFacultyWeight(question_id=str(questions[6].id), faculty_id=str(law_fac.id), weight=0.2),
    ])

    # Вопрос 8: "Мне нравится логическое мышление"
    weights_data.extend([
        QuestionFacultyWeight(question_id=str(questions[7].id), faculty_id=str(it_fac.id), weight=2.5),
        QuestionFacultyWeight(question_id=str(questions[7].id), faculty_id=str(law_fac.id), weight=2.0),
        QuestionFacultyWeight(question_id=str(questions[7].id), faculty_id=str(econ_fac.id), weight=1.8),
        QuestionFacultyWeight(question_id=str(questions[7].id), faculty_id=str(eng_fac.id), weight=2.0),
        QuestionFacultyWeight(question_id=str(questions[7].id), faculty_id=str(med_fac.id), weight=1.5),
    ])

    # Вопрос 9: "Мне нравится общаться и убеждать"
    weights_data.extend([
        QuestionFacultyWeight(question_id=str(questions[8].id), faculty_id=str(econ_fac.id), weight=2.5),
        QuestionFacultyWeight(question_id=str(questions[8].id), faculty_id=str(law_fac.id), weight=2.2),
        QuestionFacultyWeight(question_id=str(questions[8].id), faculty_id=str(med_fac.id), weight=1.5),
        QuestionFacultyWeight(question_id=str(questions[8].id), faculty_id=str(it_fac.id), weight=0.5),
        QuestionFacultyWeight(question_id=str(questions[8].id), faculty_id=str(eng_fac.id), weight=0.7),
    ])

    # Вопрос 10: "Я готов изучать сложные теоретические материалы"
    weights_data.extend([
        QuestionFacultyWeight(question_id=str(questions[9].id), faculty_id=str(med_fac.id), weight=2.5),
        QuestionFacultyWeight(question_id=str(questions[9].id), faculty_id=str(law_fac.id), weight=2.3),
        QuestionFacultyWeight(question_id=str(questions[9].id), faculty_id=str(it_fac.id), weight=2.0),
        QuestionFacultyWeight(question_id=str(questions[9].id), faculty_id=str(eng_fac.id), weight=2.0),
        QuestionFacultyWeight(question_id=str(questions[9].id), faculty_id=str(econ_fac.id), weight=1.8),
    ])

    # Вставка весов в БД
    for weight in weights_data:
        await weight.insert()

    print(f"✅ Создано {len(weights_data)} весов")

    print("\n" + "=" * 60)
    print("✅ ИНИЦИАЛИЗАЦИЯ ЗАВЕРШЕНА УСПЕШНО!")
    print("=" * 60)
    print(f"\n📊 Создано:")
    print(f"   - Факультетов: {len(faculties)}")
    print(f"   - Вопросов: {len(questions)}")
    print(f"   - Весов: {len(weights_data)}")
    print("\n💡 Теперь можно запустить приложение: uvicorn app.main:app --reload")
    print(f"📚 Swagger UI: http://localhost:8000/docs")

    # Закрытие подключения
    client.close()


if __name__ == "__main__":
    asyncio.run(init_db())
