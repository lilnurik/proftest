from fastapi import APIRouter, HTTPException, status

from app.schemas.test_session import SessionStartRequest, SessionStartResponse
from app.schemas.answer import AnswerRequest, AnswerResponse
from app.schemas.result import TestFinishResponse
from app.services.test_service import TestService

router = APIRouter()


@router.post("/start", response_model=SessionStartResponse, status_code=status.HTTP_201_CREATED)
async def start_test(request: SessionStartRequest):
    """
    Создать новую сессию тестирования

    - **course**: Курс студента (1-4)
    - **gender**: Пол
    - **full_name**: ФИО (опционально)

    Возвращает session_id для дальнейшей работы
    """
    return await TestService.start_test(request)


@router.post("/answer", response_model=AnswerResponse)
async def save_answer(request: AnswerRequest):
    """
    Сохранить ответ на вопрос

    - **session_id**: ID сессии
    - **question_id**: ID вопроса
    - **answer_value**: Оценка (1-5)

    Можно изменить ответ, отправив запрос повторно с тем же question_id
    """
    return await TestService.save_answer(request)


@router.post("/finish", response_model=TestFinishResponse)
async def finish_test(session_id: str):
    """
    Завершить тестирование и получить результаты

    - **session_id**: ID сессии

    Возвращает Top-3 наиболее подходящих факультета с процентами совместимости

    **Важно**: После завершения теста нельзя изменить ответы
    """
    return await TestService.finish_test(session_id)
