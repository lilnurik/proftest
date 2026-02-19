from fastapi import APIRouter
from typing import List

from app.schemas.question import QuestionRead
from app.models.question import Question

router = APIRouter()


@router.get("/", response_model=List[QuestionRead])
async def get_questions(active_only: bool = True):
    """
    Получить список вопросов для теста

    - **active_only**: Только активные вопросы (по умолчанию True)

    Используется фронтендом для отображения вопросов пользователю
    """
    query = Question.find()

    if active_only:
        query = query.find(Question.is_active == True)

    questions = await query.to_list()

    return [
        QuestionRead(
            id=str(q.id),
            text=q.text,
            is_active=q.is_active,
            created_at=q.created_at
        )
        for q in questions
    ]
