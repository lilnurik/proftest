from fastapi import APIRouter, HTTPException, status
from typing import List
from beanie import PydanticObjectId

from app.models.question import Question
from app.schemas.question import QuestionCreate, QuestionUpdate, QuestionRead

router = APIRouter()


@router.get("/", response_model=List[QuestionRead])
async def get_all_questions(
    skip: int = 0,
    limit: int = 100,
    active_only: bool = False
):
    """
    Получить все вопросы (включая неактивные для админа)

    - **skip**: Пропустить N записей
    - **limit**: Максимальное количество
    - **active_only**: Только активные вопросы
    """
    query = Question.find()

    if active_only:
        query = query.find(Question.is_active == True)

    questions = await query.skip(skip).limit(limit).to_list()

    return [
        QuestionRead(
            id=str(q.id),
            text=q.text,
            is_active=q.is_active,
            created_at=q.created_at
        )
        for q in questions
    ]


@router.get("/{question_id}", response_model=QuestionRead)
async def get_question(question_id: str):
    """Получить конкретный вопрос по ID"""
    question = await Question.get(PydanticObjectId(question_id))

    if not question:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Вопрос не найден"
        )

    return QuestionRead(
        id=str(question.id),
        text=question.text,
        is_active=question.is_active,
        created_at=question.created_at
    )


@router.post("/", response_model=QuestionRead, status_code=status.HTTP_201_CREATED)
async def create_question(question: QuestionCreate):
    """
    Создать новый вопрос

    **Для психолога**: Добавьте новый вопрос в банк вопросов
    """
    new_question = Question(
        text=question.text,
        is_active=question.is_active
    )
    await new_question.insert()

    return QuestionRead(
        id=str(new_question.id),
        text=new_question.text,
        is_active=new_question.is_active,
        created_at=new_question.created_at
    )


@router.put("/{question_id}", response_model=QuestionRead)
async def update_question(question_id: str, question_update: QuestionUpdate):
    """
    Обновить существующий вопрос

    **Для психолога**: Измените текст вопроса или активируйте/деактивируйте его
    """
    question = await Question.get(PydanticObjectId(question_id))

    if not question:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Вопрос не найден"
        )

    # Обновляем только переданные поля
    update_data = question_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(question, field, value)

    await question.save()

    return QuestionRead(
        id=str(question.id),
        text=question.text,
        is_active=question.is_active,
        created_at=question.created_at
    )


@router.delete("/{question_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_question(question_id: str):
    """
    Удалить вопрос

    **Внимание**: Это также удалит все веса, связанные с этим вопросом
    """
    question = await Question.get(PydanticObjectId(question_id))

    if not question:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Вопрос не найден"
        )

    await question.delete()
    return None


@router.patch("/{question_id}/toggle", response_model=QuestionRead)
async def toggle_question_active(question_id: str):
    """
    Переключить активность вопроса (активен ↔ неактивен)

    **Для психолога**: Быстрое включение/выключение вопроса без удаления
    """
    question = await Question.get(PydanticObjectId(question_id))

    if not question:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Вопрос не найден"
        )

    question.is_active = not question.is_active
    await question.save()

    return QuestionRead(
        id=str(question.id),
        text=question.text,
        is_active=question.is_active,
        created_at=question.created_at
    )
