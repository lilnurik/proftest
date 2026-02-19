from typing import List, Optional
from sqlalchemy.orm import Session

from app.crud.base import CRUDBase
from app.models.user_answer import UserAnswer
from app.schemas.answer import AnswerRequest


class CRUDUserAnswer(CRUDBase[UserAnswer, AnswerRequest, dict]):
    """CRUD операции для ответов пользователей"""

    def get_by_session(self, db: Session, session_id: int) -> List[UserAnswer]:
        """Получить все ответы для сессии"""
        return db.query(UserAnswer).filter(
            UserAnswer.session_id == session_id
        ).all()

    def get_by_session_and_question(
        self, db: Session, session_id: int, question_id: int
    ) -> Optional[UserAnswer]:
        """Получить ответ для конкретной пары сессия-вопрос"""
        return db.query(UserAnswer).filter(
            UserAnswer.session_id == session_id,
            UserAnswer.question_id == question_id
        ).first()

    def count_by_session(self, db: Session, session_id: int) -> int:
        """Подсчитать количество ответов в сессии"""
        return db.query(UserAnswer).filter(
            UserAnswer.session_id == session_id
        ).count()


user_answer = CRUDUserAnswer(UserAnswer)
