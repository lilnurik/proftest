from sqladmin import Admin, ModelView

from app.models.faculty import Faculty
from app.models.question import Question
from app.models.question_faculty_weight import QuestionFacultyWeight
from app.models.test_session import TestSession
from app.models.user_answer import UserAnswer
from app.models.test_result import TestResult


class FacultyAdmin(ModelView, model=Faculty):
    """Админ-панель для управления факультетами"""
    name = "Факультет"
    name_plural = "Факультеты"
    icon = "fa-solid fa-graduation-cap"

    column_list = [Faculty.id, Faculty.name, Faculty.is_active, Faculty.created_at]
    column_searchable_list = [Faculty.name]
    column_sortable_list = [Faculty.id, Faculty.name, Faculty.created_at]
    column_default_sort = [(Faculty.id, False)]

    form_columns = [Faculty.name, Faculty.description, Faculty.is_active]
    form_ajax_refs = {}


class QuestionAdmin(ModelView, model=Question):
    """Админ-панель для управления вопросами"""
    name = "Вопрос"
    name_plural = "Вопросы"
    icon = "fa-solid fa-question-circle"

    column_list = [Question.id, Question.text, Question.is_active, Question.created_at]
    column_searchable_list = [Question.text]
    column_sortable_list = [Question.id, Question.created_at]
    column_default_sort = [(Question.id, False)]

    # Показывать только первые 100 символов текста в списке
    column_formatters = {
        Question.text: lambda m, a: m.text[:100] + "..." if len(m.text) > 100 else m.text
    }

    form_columns = [Question.text, Question.is_active]


class WeightAdmin(ModelView, model=QuestionFacultyWeight):
    """Админ-панель для управления весами вопросов (КЛЮЧЕВАЯ ТАБЛИЦА)"""
    name = "Вес вопроса"
    name_plural = "Веса вопросов"
    icon = "fa-solid fa-balance-scale"

    column_list = [
        QuestionFacultyWeight.id,
        QuestionFacultyWeight.question_id,
        QuestionFacultyWeight.faculty_id,
        QuestionFacultyWeight.weight
    ]
    column_sortable_list = [
        QuestionFacultyWeight.id,
        QuestionFacultyWeight.weight
    ]
    column_default_sort = [(QuestionFacultyWeight.id, False)]

    form_columns = [
        QuestionFacultyWeight.question_id,
        QuestionFacultyWeight.faculty_id,
        QuestionFacultyWeight.weight
    ]


class TestSessionAdmin(ModelView, model=TestSession):
    """Админ-панель для просмотра сессий тестирования"""
    name = "Сессия тестирования"
    name_plural = "Сессии тестирования"
    icon = "fa-solid fa-clipboard-list"

    column_list = [
        TestSession.id,
        TestSession.full_name,
        TestSession.course,
        TestSession.gender,
        TestSession.is_completed,
        TestSession.created_at
    ]
    column_searchable_list = [TestSession.full_name]
    column_sortable_list = [TestSession.id, TestSession.created_at, TestSession.course]
    column_default_sort = [(TestSession.created_at, True)]

    # Фильтры
    column_filters = [TestSession.course, TestSession.gender, TestSession.is_completed]

    # Запретить создание/редактирование через админку (только через API)
    can_create = False
    can_edit = False
    can_delete = True  # Разрешить удаление тестовых данных


class UserAnswerAdmin(ModelView, model=UserAnswer):
    """Админ-панель для просмотра ответов пользователей"""
    name = "Ответ пользователя"
    name_plural = "Ответы пользователей"
    icon = "fa-solid fa-check-circle"

    column_list = [
        UserAnswer.id,
        UserAnswer.session_id,
        UserAnswer.question_id,
        UserAnswer.answer_value
    ]
    column_sortable_list = [UserAnswer.id, UserAnswer.session_id]
    column_default_sort = [(UserAnswer.id, False)]

    column_filters = [UserAnswer.session_id, UserAnswer.answer_value]

    can_create = False
    can_edit = False
    can_delete = True


class TestResultAdmin(ModelView, model=TestResult):
    """Админ-панель для просмотра результатов тестов"""
    name = "Результат теста"
    name_plural = "Результаты тестов"
    icon = "fa-solid fa-chart-bar"

    column_list = [
        TestResult.id,
        TestResult.session_id,
        TestResult.faculty_id,
        TestResult.score_raw,
        TestResult.percentage,
        TestResult.created_at
    ]
    column_sortable_list = [
        TestResult.id,
        TestResult.percentage,
        TestResult.created_at
    ]
    column_default_sort = [(TestResult.created_at, True)]

    column_filters = [TestResult.faculty_id]

    # Форматирование процентов
    column_formatters = {
        TestResult.percentage: lambda m, a: f"{m.percentage:.2f}%",
        TestResult.score_raw: lambda m, a: f"{m.score_raw:.2f}"
    }

    can_create = False
    can_edit = False
    can_delete = True


def setup_admin(admin: Admin):
    """
    Регистрация всех ModelView в админ-панели

    Порядок важен - он определяет порядок в меню
    """
    # Управление контентом (для психолога)
    admin.add_view(FacultyAdmin)
    admin.add_view(QuestionAdmin)
    admin.add_view(WeightAdmin)

    # Просмотр результатов
    admin.add_view(TestSessionAdmin)
    admin.add_view(TestResultAdmin)
    admin.add_view(UserAnswerAdmin)
