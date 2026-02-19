from typing import List, Tuple
from beanie import PydanticObjectId

from app.models.user_answer import UserAnswer
from app.models.question_faculty_weight import QuestionFacultyWeight
from app.models.faculty import Faculty


class ScoringService:
    """
    Сервис для подсчета баллов по Weighted Scoring Model

    Алгоритм:
    1. Для каждого факультета суммируем: answer_value × weight
    2. Нормализуем: percentage = (facultyScore / maxPossibleScore) × 100
    3. Сортируем по убыванию и возвращаем Top-N
    """

    @staticmethod
    async def calculate_scores(session_id: str) -> List[Tuple[str, float, float]]:
        """
        Рассчитывает баллы для всех факультетов

        Args:
            session_id: ID сессии тестирования

        Returns:
            List[(faculty_id, score_raw, percentage)]
            Отсортировано по percentage (DESC)
        """
        # Получаем все ответы сессии
        answers = await UserAnswer.find(
            UserAnswer.session_id == session_id
        ).to_list()

        if not answers:
            raise ValueError("Нет ответов для данной сессии")

        # Получаем все активные факультеты
        faculties = await Faculty.find(Faculty.is_active == True).to_list()

        if not faculties:
            raise ValueError("Нет активных факультетов в системе")

        # Инициализация хранилищ баллов
        faculty_scores = {}
        max_possible_scores = {}

        for faculty in faculties:
            faculty_id = str(faculty.id)
            faculty_scores[faculty_id] = 0.0
            max_possible_scores[faculty_id] = 0.0

        # Подсчет баллов
        for answer in answers:
            question_id = answer.question_id
            answer_value = answer.answer_value

            # Получаем веса для этого вопроса
            weights = await QuestionFacultyWeight.find(
                QuestionFacultyWeight.question_id == question_id
            ).to_list()

            for weight_obj in weights:
                faculty_id = weight_obj.faculty_id
                weight = weight_obj.weight

                if faculty_id in faculty_scores:
                    # ФОРМУЛА ЯДРА СИСТЕМЫ: facultyScore += answer_value × weight
                    faculty_scores[faculty_id] += answer_value * weight
                    # Максимально возможный балл (если бы всегда выбирали 5)
                    max_possible_scores[faculty_id] += 5 * weight

        # Нормализация в проценты
        results = []
        for faculty_id, score_raw in faculty_scores.items():
            max_score = max_possible_scores[faculty_id]
            if max_score > 0:
                percentage = (score_raw / max_score) * 100
            else:
                percentage = 0.0

            results.append((faculty_id, score_raw, percentage))

        # Сортировка по percentage (DESC)
        results.sort(key=lambda x: x[2], reverse=True)

        return results

    @staticmethod
    async def get_top_faculties(
        session_id: str,
        top_n: int = 3
    ) -> List[Tuple[Faculty, float, float, int]]:
        """
        Возвращает топ-N факультетов

        Args:
            session_id: ID сессии тестирования
            top_n: Количество топовых факультетов (по умолчанию 3)

        Returns:
            List[(Faculty, score_raw, percentage, rank)]
        """
        scores = await ScoringService.calculate_scores(session_id)
        top_scores = scores[:top_n]

        result = []
        for rank, (faculty_id, score_raw, percentage) in enumerate(top_scores, start=1):
            faculty = await Faculty.get(PydanticObjectId(faculty_id))
            if faculty:
                result.append((faculty, score_raw, percentage, rank))

        return result
