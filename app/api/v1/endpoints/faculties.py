from fastapi import APIRouter, HTTPException, status
from typing import List
from beanie import PydanticObjectId

from app.schemas.faculty import FacultyRead
from app.models.faculty import Faculty

router = APIRouter()


@router.get("/", response_model=List[FacultyRead])
async def get_faculties(
    skip: int = 0,
    limit: int = 100,
    active_only: bool = True
):
    """
    Получить список всех факультетов

    - **skip**: Пропустить N записей (пагинация)
    - **limit**: Максимальное количество записей
    - **active_only**: Только активные факультеты
    """
    query = Faculty.find()

    if active_only:
        query = query.find(Faculty.is_active == True)

    faculties = await query.skip(skip).limit(limit).to_list()

    return [
        FacultyRead(
            id=str(f.id),
            name=f.name,
            description=f.description,
            is_active=f.is_active,
            created_at=f.created_at
        )
        for f in faculties
    ]


@router.get("/{faculty_id}", response_model=FacultyRead)
async def get_faculty(faculty_id: str):
    """Получить информацию о конкретном факультете"""
    faculty = await Faculty.get(PydanticObjectId(faculty_id))

    if not faculty:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Факультет не найден"
        )

    return FacultyRead(
        id=str(faculty.id),
        name=faculty.name,
        description=faculty.description,
        is_active=faculty.is_active,
        created_at=faculty.created_at
    )
