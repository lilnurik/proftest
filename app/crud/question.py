from typing import List
from sqlalchemy.orm import Session

from app.crud.base import CRUDBase
from app.models.question import Question
from app.schemas.question import QuestionCreate, QuestionUpdate


class CRUDQuestion(CRUDBase[Question, QuestionCreate, QuestionUpdate]):
    """CRUD операции для вопросов"""

    def get_active(self, db: Session) -> List[Question]:
        """Получить все активные вопросы"""
        return db.query(Question).filter(Question.is_active == True).all()

    def count_active(self, db: Session) -> int:
        """Подсчитать количество активных вопросов"""
        return db.query(Question).filter(Question.is_active == True).count()


question = CRUDQuestion(Question)
