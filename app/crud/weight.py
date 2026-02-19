from typing import List, Optional
from sqlalchemy.orm import Session

from app.crud.base import CRUDBase
from app.models.question_faculty_weight import QuestionFacultyWeight
from app.schemas.weight import WeightCreate, WeightUpdate


class CRUDWeight(CRUDBase[QuestionFacultyWeight, WeightCreate, WeightUpdate]):
    """CRUD операции для весов вопросов"""

    def get_by_question(
        self, db: Session, question_id: int
    ) -> List[QuestionFacultyWeight]:
        """Получить все веса для вопроса"""
        return db.query(QuestionFacultyWeight).filter(
            QuestionFacultyWeight.question_id == question_id
        ).all()

    def get_by_faculty(
        self, db: Session, faculty_id: int
    ) -> List[QuestionFacultyWeight]:
        """Получить все веса для факультета"""
        return db.query(QuestionFacultyWeight).filter(
            QuestionFacultyWeight.faculty_id == faculty_id
        ).all()

    def get_by_question_and_faculty(
        self, db: Session, question_id: int, faculty_id: int
    ) -> Optional[QuestionFacultyWeight]:
        """Получить вес для конкретной пары вопрос-факультет"""
        return db.query(QuestionFacultyWeight).filter(
            QuestionFacultyWeight.question_id == question_id,
            QuestionFacultyWeight.faculty_id == faculty_id
        ).first()


weight = CRUDWeight(QuestionFacultyWeight)
