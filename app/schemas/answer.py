from pydantic import BaseModel, Field, field_validator


class AnswerRequest(BaseModel):
    """Запрос на сохранение ответа на вопрос"""
    session_id: str = Field(..., description="ID сессии тестирования")
    question_id: str = Field(..., description="ID вопроса")
    answer_value: int = Field(
        ...,
        ge=1,
        le=5,
        description="Оценка от 1 (совершенно не согласен) до 5 (полностью согласен)"
    )

    @field_validator('answer_value')
    @classmethod
    def validate_answer_value(cls, v):
        if v not in [1, 2, 3, 4, 5]:
            raise ValueError('Ответ должен быть от 1 до 5')
        return v


class AnswerResponse(BaseModel):
    """Ответ после сохранения ответа"""
    message: str = "Ответ сохранен"
    answers_count: int = Field(..., description="Количество данных ответов")
    total_questions: int = Field(..., description="Общее количество вопросов")
    is_completed: bool = Field(..., description="Все ли вопросы отвечены")
