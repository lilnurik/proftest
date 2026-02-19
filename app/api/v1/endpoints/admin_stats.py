from fastapi import APIRouter
from typing import List, Dict, Any
from datetime import datetime, timedelta
from beanie import PydanticObjectId

from app.models.test_session import TestSession
from app.models.test_result import TestResult
from app.models.faculty import Faculty
from app.models.question import Question

router = APIRouter()


@router.get("/", response_model=Dict[str, Any])
async def get_statistics():
    """
    Получить общую статистику системы

    **Для психолога**: Аналитика по всем прохождениям тестов

    Включает:
    - Общее количество тестов
    - Распределение по курсам
    - Гендерное распределение
    - Популярность факультетов
    - Средние проценты совместимости
    - Статистика за последние 30 дней
    """

    # Общая статистика
    total_sessions = await TestSession.count()
    completed_sessions = await TestSession.find(
        TestSession.is_completed == True
    ).count()
    total_questions = await Question.find(Question.is_active == True).count()
    total_faculties = await Faculty.find(Faculty.is_active == True).count()

    # Распределение по курсам
    course_distribution = {}
    for course in range(1, 5):
        count = await TestSession.find(TestSession.course == course).count()
        course_distribution[f"Курс {course}"] = count

    # Гендерное распределение
    all_sessions = await TestSession.find().to_list()
    gender_distribution = {}
    for session in all_sessions:
        gender = session.gender
        gender_distribution[gender] = gender_distribution.get(gender, 0) + 1

    # Популярность факультетов (Top-3)
    all_results = await TestResult.find().to_list()
    faculty_counts = {}

    for result in all_results:
        faculty = await Faculty.get(PydanticObjectId(result.faculty_id))
        if faculty:
            if faculty.name not in faculty_counts:
                faculty_counts[faculty.name] = {
                    "count": 0,
                    "total_percentage": 0,
                    "avg_percentage": 0
                }
            faculty_counts[faculty.name]["count"] += 1
            faculty_counts[faculty.name]["total_percentage"] += result.percentage

    # Вычисляем средний процент
    for faculty_name in faculty_counts:
        count = faculty_counts[faculty_name]["count"]
        total = faculty_counts[faculty_name]["total_percentage"]
        faculty_counts[faculty_name]["avg_percentage"] = round(total / count, 2)

    # Сортируем по количеству появлений
    top_faculties = sorted(
        [{"name": k, **v} for k, v in faculty_counts.items()],
        key=lambda x: x["count"],
        reverse=True
    )[:5]

    # Статистика за последние 30 дней
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)
    recent_sessions = await TestSession.find(
        TestSession.created_at >= thirty_days_ago
    ).count()

    # Коэффициент завершения
    completion_rate = 0
    if total_sessions > 0:
        completion_rate = round((completed_sessions / total_sessions) * 100, 2)

    return {
        "overview": {
            "total_sessions": total_sessions,
            "completed_sessions": completed_sessions,
            "completion_rate": completion_rate,
            "total_questions": total_questions,
            "total_faculties": total_faculties,
            "recent_sessions_30d": recent_sessions
        },
        "course_distribution": course_distribution,
        "gender_distribution": gender_distribution,
        "top_faculties": top_faculties,
        "generated_at": datetime.utcnow()
    }


@router.get("/faculties-analysis", response_model=List[Dict[str, Any]])
async def get_faculties_analysis():
    """
    Детальный анализ по каждому факультету

    **Для психолога**: Узнайте, какие факультеты наиболее популярны
    и какие средние баллы они получают
    """
    faculties = await Faculty.find(Faculty.is_active == True).to_list()
    results = []

    for faculty in faculties:
        faculty_results = await TestResult.find(
            TestResult.faculty_id == str(faculty.id)
        ).to_list()

        if faculty_results:
            total_percentage = sum(r.percentage for r in faculty_results)
            avg_percentage = total_percentage / len(faculty_results)
            max_percentage = max(r.percentage for r in faculty_results)
            min_percentage = min(r.percentage for r in faculty_results)

            # Количество раз, когда факультет был в Top-1
            top1_count = sum(1 for r in faculty_results if r.percentage > 50)

            results.append({
                "faculty_id": str(faculty.id),
                "faculty_name": faculty.name,
                "total_results": len(faculty_results),
                "avg_percentage": round(avg_percentage, 2),
                "max_percentage": round(max_percentage, 2),
                "min_percentage": round(min_percentage, 2),
                "top1_count": top1_count
            })
        else:
            results.append({
                "faculty_id": str(faculty.id),
                "faculty_name": faculty.name,
                "total_results": 0,
                "avg_percentage": 0,
                "max_percentage": 0,
                "min_percentage": 0,
                "top1_count": 0
            })

    # Сортируем по количеству результатов
    results.sort(key=lambda x: x["total_results"], reverse=True)

    return results


@router.get("/timeline", response_model=List[Dict[str, Any]])
async def get_timeline(days: int = 30):
    """
    Временная линия прохождений тестов

    **Для психолога**: Статистика по дням за последний период

    - **days**: Количество дней для анализа (по умолчанию 30)
    """
    start_date = datetime.utcnow() - timedelta(days=days)

    sessions = await TestSession.find(
        TestSession.created_at >= start_date
    ).to_list()

    # Группировка по дням
    daily_stats = {}
    for session in sessions:
        date_key = session.created_at.date().isoformat()
        if date_key not in daily_stats:
            daily_stats[date_key] = {
                "date": date_key,
                "total": 0,
                "completed": 0
            }
        daily_stats[date_key]["total"] += 1
        if session.is_completed:
            daily_stats[date_key]["completed"] += 1

    # Преобразуем в список и сортируем по дате
    timeline = list(daily_stats.values())
    timeline.sort(key=lambda x: x["date"])

    return timeline
