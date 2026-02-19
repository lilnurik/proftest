from fastapi import APIRouter, Query
from typing import List, Optional, Dict, Any
from datetime import datetime
from beanie import PydanticObjectId

from app.models.test_result import TestResult
from app.models.test_session import TestSession
from app.models.faculty import Faculty

router = APIRouter()


@router.get("/", response_model=Dict[str, Any])
async def get_test_results(
    skip: int = 0,
    limit: int = 20,
    faculty_id: Optional[str] = None,
    min_percentage: Optional[float] = None,
    sort_by: str = Query("created_at", regex="^(created_at|percentage)$")
):
    """
    Получить список результатов тестов с пагинацией

    **Для психолога**: Просмотрите все прохождения тестов с фильтрацией

    - **skip**: Пропустить N записей (для пагинации)
    - **limit**: Количество записей на странице
    - **faculty_id**: Фильтр по факультету
    - **min_percentage**: Минимальный процент совместимости
    - **sort_by**: Сортировка (created_at или percentage)
    """
    query = TestResult.find()

    # Фильтрация
    if faculty_id:
        query = query.find(TestResult.faculty_id == faculty_id)
    if min_percentage is not None:
        query = query.find(TestResult.percentage >= min_percentage)

    # Сортировка
    if sort_by == "percentage":
        query = query.sort(-TestResult.percentage)
    else:
        query = query.sort(-TestResult.created_at)

    # Общее количество (для пагинации)
    total = await query.count()

    # Получение данных
    results = await query.skip(skip).limit(limit).to_list()

    # Обогащение данных
    enriched_results = []
    for result in results:
        # Получаем сессию
        session = await TestSession.get(PydanticObjectId(result.session_id))
        # Получаем факультет
        faculty = await Faculty.get(PydanticObjectId(result.faculty_id))

        enriched_results.append({
            "result_id": str(result.id),
            "session_id": result.session_id,
            "student_name": session.full_name if session and session.full_name else "Анонимный",
            "course": session.course if session else None,
            "gender": session.gender if session else None,
            "faculty_id": result.faculty_id,
            "faculty_name": faculty.name if faculty else "Удален",
            "score_raw": round(result.score_raw, 2),
            "percentage": round(result.percentage, 2),
            "created_at": result.created_at,
            "is_top_choice": result.percentage > 50  # Вероятно Top-1
        })

    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "results": enriched_results,
        "has_more": (skip + limit) < total
    }


@router.get("/session/{session_id}", response_model=Dict[str, Any])
async def get_session_results(session_id: str):
    """
    Получить детальные результаты конкретной сессии

    **Для психолога**: Посмотрите полные результаты студента

    Включает:
    - Информацию о студенте
    - Топ-3 факультета
    - Все ответы на вопросы
    """
    # Получаем сессию
    session = await TestSession.get(PydanticObjectId(session_id))

    if not session:
        from fastapi import HTTPException, status
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Сессия не найдена"
        )

    # Получаем результаты
    results = await TestResult.find(
        TestResult.session_id == session_id
    ).sort(-TestResult.percentage).to_list()

    # Обогащение данных о факультетах
    faculty_results = []
    for idx, result in enumerate(results, 1):
        faculty = await Faculty.get(PydanticObjectId(result.faculty_id))
        faculty_results.append({
            "rank": idx,
            "faculty_name": faculty.name if faculty else "Удален",
            "faculty_description": faculty.description if faculty else "",
            "score_raw": round(result.score_raw, 2),
            "percentage": round(result.percentage, 2)
        })

    # Получаем ответы пользователя
    from app.models.user_answer import UserAnswer
    from app.models.question import Question

    answers = await UserAnswer.find(
        UserAnswer.session_id == session_id
    ).to_list()

    user_answers = []
    for answer in answers:
        question = await Question.get(PydanticObjectId(answer.question_id))
        user_answers.append({
            "question_text": question.text if question else "Удален",
            "answer_value": answer.answer_value
        })

    return {
        "session_info": {
            "session_id": str(session.id),
            "full_name": session.full_name or "Анонимный",
            "course": session.course,
            "gender": session.gender,
            "created_at": session.created_at,
            "is_completed": session.is_completed
        },
        "top_faculties": faculty_results[:3],
        "all_faculties": faculty_results,
        "user_answers": user_answers,
        "total_answers": len(user_answers)
    }


@router.get("/export", response_model=List[Dict[str, Any]])
async def export_results(
    format: str = Query("json", regex="^(json|csv)$"),
    faculty_id: Optional[str] = None
):
    """
    Экспорт всех результатов

    **Для психолога**: Экспортируйте данные для анализа в Excel/Python

    - **format**: Формат данных (json или csv)
    - **faculty_id**: Фильтр по факультету
    """
    query = TestResult.find()

    if faculty_id:
        query = query.find(TestResult.faculty_id == faculty_id)

    results = await query.to_list()

    export_data = []
    for result in results:
        session = await TestSession.get(PydanticObjectId(result.session_id))
        faculty = await Faculty.get(PydanticObjectId(result.faculty_id))

        export_data.append({
            "session_id": result.session_id,
            "student_name": session.full_name if session and session.full_name else "Анонимный",
            "course": session.course if session else None,
            "gender": session.gender if session else None,
            "faculty_name": faculty.name if faculty else "Удален",
            "score_raw": round(result.score_raw, 2),
            "percentage": round(result.percentage, 2),
            "created_at": result.created_at.isoformat(),
        })

    return export_data


@router.delete("/session/{session_id}")
async def delete_session_results(session_id: str):
    """
    Удалить все результаты сессии

    **Внимание**: Это удалит сессию, все ответы и результаты
    """
    from app.models.user_answer import UserAnswer

    # Удаляем результаты
    await TestResult.find(TestResult.session_id == session_id).delete()

    # Удаляем ответы
    await UserAnswer.find(UserAnswer.session_id == session_id).delete()

    # Удаляем сессию
    session = await TestSession.get(PydanticObjectId(session_id))
    if session:
        await session.delete()

    return {
        "message": "Сессия и все связанные данные успешно удалены",
        "session_id": session_id
    }
