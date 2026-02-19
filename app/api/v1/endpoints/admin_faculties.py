from fastapi import APIRouter, HTTPException, status
from typing import List
from beanie import PydanticObjectId

from app.models.faculty import Faculty
from app.schemas.faculty import FacultyCreate, FacultyUpdate, FacultyRead

router = APIRouter()


@router.get("/", response_model=List[FacultyRead])
async def get_all_faculties(
    skip: int = 0,
    limit: int = 100,
    active_only: bool = False
):
    """
    Получить все факультеты (включая неактивные для админа)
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


@router.post("/", response_model=FacultyRead, status_code=status.HTTP_201_CREATED)
async def create_faculty(faculty: FacultyCreate):
    """
    Создать новый факультет

    **Для психолога**: Добавьте новый факультет в систему
    """
    # Проверка на дубликат имени
    existing = await Faculty.find_one(Faculty.name == faculty.name)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Факультет с именем '{faculty.name}' уже существует"
        )

    new_faculty = Faculty(
        name=faculty.name,
        description=faculty.description,
        is_active=faculty.is_active
    )
    await new_faculty.insert()

    return FacultyRead(
        id=str(new_faculty.id),
        name=new_faculty.name,
        description=new_faculty.description,
        is_active=new_faculty.is_active,
        created_at=new_faculty.created_at
    )


@router.put("/{faculty_id}", response_model=FacultyRead)
async def update_faculty(faculty_id: str, faculty_update: FacultyUpdate):
    """
    Обновить существующий факультет

    **Для психолога**: Измените название, описание или активность факультета
    """
    faculty = await Faculty.get(PydanticObjectId(faculty_id))

    if not faculty:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Факультет не найден"
        )

    # Обновляем только переданные поля
    update_data = faculty_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(faculty, field, value)

    await faculty.save()

    return FacultyRead(
        id=str(faculty.id),
        name=faculty.name,
        description=faculty.description,
        is_active=faculty.is_active,
        created_at=faculty.created_at
    )


@router.delete("/{faculty_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_faculty(faculty_id: str):
    """
    Удалить факультет

    **Внимание**: Это также удалит все веса, связанные с этим факультетом
    """
    faculty = await Faculty.get(PydanticObjectId(faculty_id))

    if not faculty:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Факультет не найден"
        )

    await faculty.delete()
    return None
