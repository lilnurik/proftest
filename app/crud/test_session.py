from sqlalchemy.orm import Session

from app.crud.base import CRUDBase
from app.models.test_session import TestSession
from app.schemas.test_session import SessionStartRequest


class CRUDTestSession(CRUDBase[TestSession, SessionStartRequest, dict]):
    """CRUD операции для сессий тестирования"""

    def mark_completed(self, db: Session, session_id: int) -> TestSession:
        """Отметить сессию как завершенную"""
        session = self.get(db, session_id)
        if session:
            session.is_completed = True
            db.commit()
            db.refresh(session)
        return session


test_session = CRUDTestSession(TestSession)
