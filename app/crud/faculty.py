from typing import List
from sqlalchemy.orm import Session

from app.crud.base import CRUDBase
from app.models.faculty import Faculty
from app.schemas.faculty import FacultyCreate, FacultyUpdate


class CRUDFaculty(CRUDBase[Faculty, FacultyCreate, FacultyUpdate]):
    """CRUD операции для факультетов"""

    def get_active(self, db: Session) -> List[Faculty]:
        """Получить все активные факультеты"""
        return db.query(Faculty).filter(Faculty.is_active == True).all()

    def get_by_name(self, db: Session, name: str) -> Faculty:
        """Получить факультет по имени"""
        return db.query(Faculty).filter(Faculty.name == name).first()


faculty = CRUDFaculty(Faculty)
