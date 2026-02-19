from typing import List
from sqlalchemy.orm import Session

from app.crud.base import CRUDBase
from app.models.test_result import TestResult
from pydantic import BaseModel


class TestResultCreate(BaseModel):
    """Схема для создания результата теста"""
    session_id: int
    faculty_id: int
    score_raw: float
    percentage: float


class CRUDTestResult(CRUDBase[TestResult, TestResultCreate, dict]):
    """CRUD операции для результатов тестов"""

    def get_by_session(self, db: Session, session_id: int) -> List[TestResult]:
        """Получить все результаты для сессии"""
        return db.query(TestResult).filter(
            TestResult.session_id == session_id
        ).order_by(TestResult.percentage.desc()).all()


test_result = CRUDTestResult(TestResult)
