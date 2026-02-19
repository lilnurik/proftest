from fastapi import APIRouter

from app.api.v1.endpoints import (
    test,
    faculties,
    questions,
    health,
    auth,
    admin_questions,
    admin_faculties,
    admin_weights,
    admin_stats,
    admin_results
)

api_router = APIRouter()

# Публичные endpoints
api_router.include_router(test.router, prefix="/test", tags=["Testing"])
api_router.include_router(faculties.router, prefix="/faculties", tags=["Faculties"])
api_router.include_router(questions.router, prefix="/questions", tags=["Questions"])
api_router.include_router(health.router, tags=["Health"])

# Аутентификация
api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])

# Админ endpoints для психолога
api_router.include_router(
    admin_questions.router,
    prefix="/admin/questions",
    tags=["Admin - Вопросы"]
)
api_router.include_router(
    admin_faculties.router,
    prefix="/admin/faculties",
    tags=["Admin - Факультеты"]
)
api_router.include_router(
    admin_weights.router,
    prefix="/admin/weights",
    tags=["Admin - Веса вопросов"]
)
api_router.include_router(
    admin_stats.router,
    prefix="/admin/statistics",
    tags=["Admin - Статистика"]
)
api_router.include_router(
    admin_results.router,
    prefix="/admin/results",
    tags=["Admin - Результаты тестов"]
)
