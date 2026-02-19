from fastapi import APIRouter, HTTPException, status
from typing import List, Optional
from beanie import PydanticObjectId

from app.models.question_faculty_weight import QuestionFacultyWeight
from app.models.question import Question
from app.models.faculty import Faculty
from app.schemas.weight import WeightCreate, WeightUpdate, WeightRead

router = APIRouter()


@router.get("/", response_model=List[dict])
async def get_all_weights(
    question_id: Optional[str] = None,
    faculty_id: Optional[str] = None,
    skip: int = 0,
    limit: int = 100
):
    """
    Получить все веса с деталями вопросов и факультетов

    - **question_id**: Фильтр по вопросу
    - **faculty_id**: Фильтр по факультету
    """
    query = QuestionFacultyWeight.find()

    if question_id:
        query = query.find(QuestionFacultyWeight.question_id == question_id)
    if faculty_id:
        query = query.find(QuestionFacultyWeight.faculty_id == faculty_id)

    weights = await query.skip(skip).limit(limit).to_list()

    # Обогащаем данные информацией о вопросах и факультетах
    result = []
    for weight in weights:
        question = await Question.get(PydanticObjectId(weight.question_id))
        faculty = await Faculty.get(PydanticObjectId(weight.faculty_id))

        result.append({
            "id": str(weight.id),
            "question_id": weight.question_id,
            "question_text": question.text if question else "Удален",
            "faculty_id": weight.faculty_id,
            "faculty_name": faculty.name if faculty else "Удален",
            "weight": weight.weight
        })

    return result


@router.get("/{weight_id}", response_model=WeightRead)
async def get_weight(weight_id: str):
    """Получить конкретный вес по ID"""
    weight = await QuestionFacultyWeight.get(PydanticObjectId(weight_id))

    if not weight:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Вес не найден"
        )

    return WeightRead(
        id=str(weight.id),
        question_id=weight.question_id,
        faculty_id=weight.faculty_id,
        weight=weight.weight
    )


@router.post("/", response_model=WeightRead, status_code=status.HTTP_201_CREATED)
async def create_weight(weight: WeightCreate):
    """
    Создать новый вес влияния вопроса на факультет

    **Для психолога**: Настройте, насколько сильно ответ на вопрос влияет на факультет

    **Значения weight:**
    - 0.0 - Нет влияния
    - 0.5 - Слабое влияние
    - 1.0 - Среднее влияние
    - 2.0 - Сильное влияние
    - 3.0 - Очень сильное влияние
    """
    # Проверка существования вопроса
    question = await Question.get(PydanticObjectId(weight.question_id))
    if not question:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Вопрос не найден"
        )

    # Проверка существования факультета
    faculty = await Faculty.get(PydanticObjectId(weight.faculty_id))
    if not faculty:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Факультет не найден"
        )

    # Проверка на дубликат
    existing = await QuestionFacultyWeight.find_one(
        QuestionFacultyWeight.question_id == weight.question_id,
        QuestionFacultyWeight.faculty_id == weight.faculty_id
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Вес для этой пары вопрос-факультет уже существует. Используйте PUT для обновления."
        )

    new_weight = QuestionFacultyWeight(
        question_id=weight.question_id,
        faculty_id=weight.faculty_id,
        weight=weight.weight
    )
    await new_weight.insert()

    return WeightRead(
        id=str(new_weight.id),
        question_id=new_weight.question_id,
        faculty_id=new_weight.faculty_id,
        weight=new_weight.weight
    )


@router.put("/{weight_id}", response_model=WeightRead)
async def update_weight(weight_id: str, weight_update: WeightUpdate):
    """
    Обновить существующий вес

    **Для психолога**: Измените силу влияния вопроса на факультет
    """
    weight = await QuestionFacultyWeight.get(PydanticObjectId(weight_id))

    if not weight:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Вес не найден"
        )

    weight.weight = weight_update.weight
    await weight.save()

    return WeightRead(
        id=str(weight.id),
        question_id=weight.question_id,
        faculty_id=weight.faculty_id,
        weight=weight.weight
    )


@router.delete("/{weight_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_weight(weight_id: str):
    """
    Удалить вес

    **Внимание**: Это уменьшит влияние вопроса на факультет в расчетах
    """
    weight = await QuestionFacultyWeight.get(PydanticObjectId(weight_id))

    if not weight:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Вес не найден"
        )

    await weight.delete()
    return None


@router.post("/bulk", response_model=dict, status_code=status.HTTP_201_CREATED)
async def create_weights_bulk(weights: List[WeightCreate]):
    """
    Массовое создание весов

    **Для психолога**: Создайте веса для нового вопроса сразу для всех факультетов

    **Пример**: Новый вопрос нужно связать со всеми 5 факультетами
    """
    created = []
    errors = []

    for weight in weights:
        try:
            # Проверка существования
            existing = await QuestionFacultyWeight.find_one(
                QuestionFacultyWeight.question_id == weight.question_id,
                QuestionFacultyWeight.faculty_id == weight.faculty_id
            )

            if not existing:
                new_weight = QuestionFacultyWeight(
                    question_id=weight.question_id,
                    faculty_id=weight.faculty_id,
                    weight=weight.weight
                )
                await new_weight.insert()
                created.append(str(new_weight.id))
            else:
                errors.append(f"Вес уже существует: {weight.question_id} - {weight.faculty_id}")

        except Exception as e:
            errors.append(f"Ошибка: {str(e)}")

    return {
        "created_count": len(created),
        "created_ids": created,
        "errors": errors
    }
