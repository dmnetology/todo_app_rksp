from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.database import get_db
from app.models.task import TaskPriority
from app.models.user import User
from app.schemas.task import (
    PaginatedTasks,
    TasksStats,
    TaskCreate,
    TaskRead,
    TaskUpdate,
    TaskStatusUpdate,
    TaskEstimateResponse,
)
from app.services.task_service import (
    InvalidSortFieldError,
    create_task,
    get_completed_by_month,
    get_tasks_page,
    get_tasks_stats,
    get_task_by_id,
    get_top_categories,
    update_task,
    delete_task,
    update_task_status,
)

from app.services.ai_service import predict_task_duration

router = APIRouter(prefix="/tasks", tags=["Tasks"])


@router.post(
    "",
    response_model=TaskRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_new_task(
    data: TaskCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Создаёт новую задачу для текущего пользователя.

    Шаги:
    1. Получаем данные задачи из тела запроса.
    2. Определяем текущего пользователя через access-token.
    3. Используем сервисный слой для создания задачи.
    4. Возвращаем созданную задачу в формате TaskRead.
    """
    return await create_task(db, data, current_user)


@router.get("", response_model=PaginatedTasks)
def read_tasks(
    page: int = Query(default=1, ge=1, description="Номер страницы (с 1)"),
    per_page: int = Query(default=10, ge=1, le=100, description="Записей на странице"),
    # Точные фильтры
    is_completed: bool | None = None,
    category_id: int | None = None,
    priority: TaskPriority | None = None,
    # Диапазон по сроку выполнения
    due_after: datetime | None = None,
    due_before: datetime | None = None,
    # Поиск по подстроке (регистронезависимый)
    search: str | None = Query(default=None, min_length=2, max_length=100),
    # Сортировка (из работы №5)
    sort_by: str = Query(default="created_at", pattern="^(priority|due_date|created_at|title)$"),
    sort_order: str = Query(default="asc", pattern="^(asc|desc)$"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Комбинированный эндпоинт: фильтры → поиск → метаданные → сортировка → пагинация.

    - page\per_page — пагинация с метаданными (total, total_pages);
    - sort_by — поле сортировки из белого списка;
    - sort_order — направление (asc\desc);
    - фильтры: is_completed, category_id, priority, due_after\due_before;
    - search — регистронезависимый поиск по title И description.

    Валидированные Query-параметры дают 422 при некорректных значениях;
    поле сортировки вне белого списка обрабатывается сервисом как 400.
    """
    try:
        return get_tasks_page(
            db=db,
            user=current_user,
            page=page,
            per_page=per_page,
            is_completed=is_completed,
            category_id=category_id,
            priority=priority,
            due_after=due_after,
            due_before=due_before,
            search=search,
            sort_by=sort_by,
            sort_order=sort_order,
        )
    except InvalidSortFieldError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/ai/estimate", response_model=TaskEstimateResponse)
async def estimate_task_time(
    title: str = Query(..., min_length=1),
    category_id: int = Query(..., ge=1),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Возвращает прогноз времени выполнения задачи.

    Логика прогноза:
    - сначала ищется точное совпадение по названию и категории;
    - затем ищется похожее совпадение по названию и категории;
    - если совпадений по названию нет, используется статистика по категории;
    - если данных по категории нет, используется общая статистика пользователя;
    - если данных нет совсем, возвращается значение по умолчанию.
    """

    predicted_minutes, source = await predict_task_duration(
        db=db,
        user_id=current_user.id,
        title=title,
        category_id=category_id,
    )

    return TaskEstimateResponse(predicted_minutes=predicted_minutes, source=source)


@router.get("/stats", response_model=TasksStats)
def tasks_stats(
    category_id: int | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Статистика задач пользователя: суммы, среднее, группировки по приоритету и категории."""
    return get_tasks_stats(db=db, user=current_user, category_id=category_id)


@router.get("/report/by-month")
def report_by_month(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Отчёт: количество выполненных задач по месяцам."""
    return get_completed_by_month(db=db, user=current_user)


@router.get("/report/top-categories")
def report_top_categories(
    limit: int = Query(default=5, ge=1, le=20),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Отчёт: топ-N категорий по активности пользователя."""
    return get_top_categories(db=db, user=current_user, limit=limit)


@router.get("/{task_id}", response_model=TaskRead)
def read_task(
    task_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Возвращает одну задачу по её идентификатору.

    Важно:
    - ищется только задача текущего пользователя;
    - если задача не найдена, сервисный слой вернёт 404.
    """
    return get_task_by_id(db, task_id, current_user)


@router.put("/{task_id}", response_model=TaskRead)
def edit_task(
    task_id: int,
    data: TaskUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Полностью или частично обновляет задачу.

    На уровне API:
    - принимаются новые данные задачи;
    - передаются в сервисный слой;
    - возвращается обновлённая запись.

    Проверка прав доступа выполняется внутри сервисов.
    """
    return update_task(db, task_id, data, current_user)


@router.patch("/{task_id}/status", response_model=TaskRead)
def change_task_status(
    task_id: int,
    data: TaskStatusUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Изменяет только статус выполнения задачи.

    Этот эндпоинт удобен для сценариев:
    - отметить задачу выполненной;
    - снять отметку выполнения;
    - сохранить фактическое время выполнения.
    """
    return update_task_status(db, task_id, data, current_user)


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_task(
    task_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Удаляет задачу текущего пользователя.

    Возвращает статус 204 No Content, если удаление прошло успешно.
    """
    delete_task(db, task_id, current_user)
