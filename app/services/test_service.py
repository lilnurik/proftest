from fastapi import HTTPException, status
from datetime import datetime
from beanie import PydanticObjectId

from app.models.test_session import TestSession
from app.models.question import Question
from app.models.user_answer import UserAnswer
from app.models.test_result import TestResult
from app.schemas.test_session import SessionStartRequest, SessionStartResponse
from app.schemas.answer import AnswerRequest, AnswerResponse
from app.schemas.result import TestFinishResponse, FacultyScore
from app.services.scoring_service import ScoringService


class TestService:
    """Сервис для управления жизненным циклом тестирования"""

    @staticmethod
    async def start_test(request: SessionStartRequest) -> SessionStartResponse:
        """
        Создание новой сессии тестирования

        Args:
            request: Данные для старта теста (курс, пол, ФИО)

        Returns:
            SessionStartResponse с session_id и количеством вопросов
        """
        # Подсчитываем активные вопросы
        active_questions_count = await Question.find(
            Question.is_active == True
        ).count()

        if active_questions_count == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Нет активных вопросов в системе. Обратитесь к администратору."
            )

        # Создаем сессию
        session = TestSession(
            full_name=request.full_name,
            course=request.course,
            gender=request.gender,
            is_completed=False
        )
        await session.insert()

        return SessionStartResponse(
            session_id=str(session.id),
            total_questions=active_questions_count
        )

    @staticmethod
    async def save_answer(request: AnswerRequest) -> AnswerResponse:
        """
        Сохранение ответа на вопрос

        Args:
            request: Данные ответа (session_id, question_id, answer_value)

        Returns:
            AnswerResponse с прогрессом прохождения теста
        """
        # Проверяем существование сессии
        session = await TestSession.get(PydanticObjectId(request.session_id))

        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Сессия не найдена"
            )

        if session.is_completed:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Тестирование уже завершено. Нельзя изменить ответы."
            )

        # Проверяем вопрос
        question = await Question.get(PydanticObjectId(request.question_id))

        if not question or not question.is_active:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Вопрос не найден или неактивен"
            )

        # Проверяем дубликат ответа
        existing_answer = await UserAnswer.find_one(
            UserAnswer.session_id == request.session_id,
            UserAnswer.question_id == request.question_id
        )

        if existing_answer:
            # Обновляем существующий ответ
            existing_answer.answer_value = request.answer_value
            await existing_answer.save()
        else:
            # Создаем новый ответ
            answer = UserAnswer(
                session_id=request.session_id,
                question_id=request.question_id,
                answer_value=request.answer_value
            )
            await answer.insert()

        # Подсчитываем прогресс
        answers_count = await UserAnswer.find(
            UserAnswer.session_id == request.session_id
        ).count()

        total_questions = await Question.find(Question.is_active == True).count()

        return AnswerResponse(
            answers_count=answers_count,
            total_questions=total_questions,
            is_completed=(answers_count >= total_questions)
        )

    @staticmethod
    async def finish_test(session_id: str) -> TestFinishResponse:
        """
        Завершение теста и подсчет результатов

        Args:
            session_id: ID сессии тестирования

        Returns:
            TestFinishResponse с Top-3 факультетами
        """
        # Проверяем сессию
        session = await TestSession.get(PydanticObjectId(session_id))

        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Сессия не найдена"
            )

        if session.is_completed:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Тестирование уже завершено ранее"
            )

        # Проверяем наличие ответов
        answers_count = await UserAnswer.find(
            UserAnswer.session_id == session_id
        ).count()

        if answers_count == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Нет ответов для завершения теста"
            )

        # Рассчитываем баллы (ЯДРО СИСТЕМЫ)
        try:
            top_faculties_data = await ScoringService.get_top_faculties(session_id, top_n=3)
        except ValueError as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(e)
            )

        # Сохраняем результаты в БД
        for faculty, score_raw, percentage, rank in top_faculties_data:
            result = TestResult(
                session_id=session_id,
                faculty_id=str(faculty.id),
                score_raw=score_raw,
                percentage=percentage
            )
            await result.insert()

        # Помечаем сессию как завершенную
        session.is_completed = True
        await session.save()

        # Формируем ответ
        top_faculties = [
            FacultyScore(
                faculty_id=str(faculty.id),
                faculty_name=faculty.name,
                faculty_description=faculty.description or "",
                score_raw=round(score_raw, 2),
                percentage=round(percentage, 2),
                rank=rank
            )
            for faculty, score_raw, percentage, rank in top_faculties_data
        ]

        return TestFinishResponse(
            session_id=session_id,
            completed_at=datetime.utcnow(),
            total_answers=answers_count,
            top_faculties=top_faculties
        )
