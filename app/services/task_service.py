from datetime import datetime, UTC

from sqlalchemy import case, func, or_
from sqlalchemy.orm import Session, joinedload

from app.core.exceptions import NotFoundError
from app.models.category import Category
from app.models.task import Task, TaskPriority
from app.models.user import User
from app.schemas.task import TaskCreate, TaskUpdate, TaskStatusUpdate
from app.services.ai_service import predict_task_duration

# Белый список полей сортировки: защита от SQL-инъекций (слайд 13)
ALLOWED_SORT_FIELDS = frozenset({"priority", "due_date", "created_at", "title"})

# Правильный порядок приоритетов: high → medium → low
PRIORITY_RANK = {
    TaskPriority.high: 0,
    TaskPriority.medium: 1,
    TaskPriority.low: 2,
}


class InvalidSortFieldError(ValueError):
    """Поле сортировки вне белого списка."""


def validate_category_owner(
    db: Session,
    category_id: int | None,
    user_id: int,
) -> None:
    """
    Проверяет, что указанная категория принадлежит текущему пользователю.

    Это нужно для защиты от ситуации, когда пользователь пытается
    привязать задачу к чужой категории.

    Если category_id равен None, проверка не выполняется.
    """
    if category_id is None:
        return

    category = db.query(Category).filter(
        Category.id == category_id,
        Category.user_id == user_id,
    ).first()

    if not category:
        raise NotFoundError("Category", category_id)  # обработчик (А.5) вернёт 404 {detail, error_code}


async def create_task(db: Session, data: TaskCreate, user: User) -> Task:
    """
    Создаёт новую задачу для пользователя.

    Алгоритм:
    1. Проверяет, принадлежит ли категория пользователю.
    2. Определяет estimated_minutes:
       - если значение передано, использует его;
       - если нет, запрашивает прогноз у AI-сервиса.
    3. Создаёт объект Task.
    4. Сохраняет задачу в базе данных.
    """
    validate_category_owner(db, data.category_id, user.id)

    estimated_minutes = data.estimated_minutes

    if estimated_minutes is None:
        estimated_minutes, _ = await predict_task_duration(
            db=db,
            user_id=user.id,
            title=data.title,
            category_id=data.category_id,
        )

    task = Task(
        title=data.title,
        description=data.description,
        category_id=data.category_id,
        priority=data.priority,
        due_date=data.due_date,
        estimated_minutes=estimated_minutes,
        owner_id=user.id,
    )

    db.add(task)
    db.commit()
    db.refresh(task)

    return task


def get_tasks_page(
    db: Session,
    user: User,
    page: int,
    per_page: int,
    is_completed: bool | None,
    category_id: int | None,
    priority: TaskPriority | None = None,
    due_after: datetime | None = None,
    due_before: datetime | None = None,
    search: str | None = None,
    sort_by: str = "created_at",
    sort_order: str = "asc",
) -> dict:
    """
    Список задач с пагинацией (page\per_page), метаданными и сортировкой.

    Комбинированный эндпоинт: фильтры → поиск → метаданные → сортировка → пагинация.

    Один построенный query используется и для count(), и для выборки —
    без пересоздания (слайд 13, «двойной запрос к БД»).
    """
    if sort_by not in ALLOWED_SORT_FIELDS:
        raise InvalidSortFieldError(
            f"Поле сортировки «{sort_by}» недопустимо: "
            f"допустимы {sorted(ALLOWED_SORT_FIELDS)}"
        )

    query = db.query(Task).filter(Task.owner_id == user.id)

    # 1. Фильтрация (каждый параметр добавляет условие WHERE — слайд 3)
    if is_completed is not None:
        query = query.filter(Task.is_completed == is_completed)
    if category_id is not None:
        query = query.filter(Task.category_id == category_id)
    if priority is not None:
        query = query.filter(Task.priority == priority)
    if due_after is not None:
        query = query.filter(Task.due_date >= due_after)
    if due_before is not None:
        query = query.filter(Task.due_date <= due_before)

    # 2. Поиск: ILIKE по двум текстовым полям через ИЛИ
    if search:
        pattern = f"%{search}%"
        query = query.filter(or_(Task.title.ilike(pattern), Task.description.ilike(pattern)))

    # 3. Метаданные считаются ПОСЛЕ фильтров и поиска (слайд 13)
    total = query.count()

    # 4. Сортировка (как в работе №5): CASE для правильного порядка приоритетов.
    if sort_by == "priority":
        # CASE: порядок high → medium → low вместо алфавитного порядка enum-строк.
        sort_column = case(
            (Task.priority == TaskPriority.high, 0),
            (Task.priority == TaskPriority.medium, 1),
            else_=2,
        )
    else:
        sort_column = getattr(Task, sort_by)
    if sort_order == "desc":
        sort_column = sort_column.desc()
    query = query.order_by(sort_column)

    # 5. Пагинация: joinedload категории — только на выборке страницы (борьба с N+1)
    items = (
        query.options(joinedload(Task.category))
        .offset((page - 1) * per_page)
        .limit(per_page)
        .all()
    )
    total_pages = (total + per_page - 1) // per_page

    return {
        "items": items,
        "total": total,
        "page": page,
        "per_page": per_page,
        "total_pages": total_pages,
    }


def get_task_by_id(db: Session, task_id: int, user: User) -> Task:
    """
    Возвращает задачу по её идентификатору.

    Ищет только среди задач текущего пользователя.
    Если задача не найдена, возбуждается NotFoundError —
    обработчик (А.5) вернёт 404 {detail, error_code}.
    """
    task = db.query(Task).filter(
        Task.id == task_id,
        Task.owner_id == user.id,
    ).first()

    if not task:
        raise NotFoundError("Task", task_id)  # 404 {detail, error_code}

    return task


def get_tasks_stats(db: Session, user: User, category_id: int | None = None) -> dict:
    """Статистика задач пользователя: суммы, среднее, группировки по приоритету и категории."""
    base = db.query(Task).filter(Task.owner_id == user.id)
    if category_id is not None:
        base = base.filter(Task.category_id == category_id)

    total = base.with_entities(func.count(Task.id)).scalar()               # COUNT
    completed = base.filter(Task.is_completed.is_(True)).count()
    agg = base.with_entities(
        func.coalesce(func.sum(Task.estimated_minutes), 0).label("planned"),
        func.coalesce(func.sum(Task.actual_minutes), 0).label("actual"),
        func.avg(Task.actual_minutes).label("avg_actual"),                 # AVG
    ).first()

    by_priority = base.with_entities(Task.priority, func.count(Task.id)).group_by(Task.priority).all()
    by_category = (
        base.join(Category, Task.category_id == Category.id, isouter=True)
        .with_entities(Category.name, func.count(Task.id).label("cnt"))
        .group_by(Category.name)
        .all()
    )

    return {
        "total_tasks": total,
        "completed_tasks": completed,
        "active_tasks": total - completed,
        "completion_rate": round(completed / total, 4) if total else 0.0,
        "planned_minutes": agg.planned,
        "actual_minutes": agg.actual,
        "avg_actual_minutes": agg.avg_actual,
        "by_priority": [{"priority": p.value, "count": c} for p, c in by_priority],
        "by_category": [{"name": n, "count": c} for n, c in by_category],
    }


def _format_month(value) -> str:
    """SQLite strftime уже даёт строку «ГГГГ-ММ»; PostgreSQL date_trunc — datetime."""
    if isinstance(value, str):
        return value
    return value.strftime("%Y-%m")


def get_completed_by_month(db: Session, user: User) -> list[dict]:
    """Отчёт «выполнено по месяцам» (PostgreSQL date_trunc).

    Для тестов на SQLite применять ветвление по диалекту:
    PostgreSQL: func.date_trunc('month', Task.completed_at);
    SQLite: func.strftime('%Y-%m', Task.completed_at).
    """
    if db.bind.dialect.name == "sqlite":
        month = func.strftime("%Y-%m", Task.completed_at).label("month")
    else:
        month = func.date_trunc("month", Task.completed_at).label("month")
    rows = (
        db.query(month, func.count(Task.id).label("completed"))
        .filter(Task.owner_id == user.id, Task.is_completed.is_(True))
        .group_by(month)
        .order_by(month)
        .all()
    )
    return [{"month": _format_month(r.month), "completed": r.completed} for r in rows]


def get_top_categories(db: Session, user: User, limit: int = 5) -> list[dict]:
    """Отчёт «топ-N категорий» по числу задач и суммарным фактическим затратам."""
    rows = (
        db.query(
            Category.name.label("name"),
            func.count(Task.id).label("tasks"),
            func.coalesce(func.sum(Task.actual_minutes), 0).label("minutes"),
        )
        .join(Task, Task.category_id == Category.id)
        .filter(Task.owner_id == user.id)
        .group_by(Category.name)
        .order_by(func.count(Task.id).desc())
        .limit(limit)
        .all()
    )
    return [{"name": r.name, "tasks": r.tasks, "minutes": r.minutes} for r in rows]


def update_task(
    db: Session,
    task_id: int,
    data: TaskUpdate,
    user: User,
) -> Task:
    """
    Обновляет задачу пользователя.

    Используется частичное обновление:
    - передаются только поля, которые нужно изменить;
    - остальные поля остаются без изменений.

    Если обновляется category_id, проверяется,
    принадлежит ли категория текущему пользователю.
    """
    task = get_task_by_id(db, task_id, user)

    update_data = data.model_dump(exclude_unset=True)

    if "category_id" in update_data:
        validate_category_owner(db, update_data["category_id"], user.id)

    for field, value in update_data.items():
        setattr(task, field, value)

    db.commit()
    db.refresh(task)

    return task


def delete_task(db: Session, task_id: int, user: User) -> None:
    """
    Удаляет задачу пользователя.

    Сначала задача ищется только в рамках задач текущего пользователя,
    затем удаляется из базы.
    """
    task = get_task_by_id(db, task_id, user)

    db.delete(task)
    db.commit()


def update_task_status(
    db: Session,
    task_id: int,
    data: TaskStatusUpdate,
    user: User,
) -> Task:
    """
    Изменяет статус выполнения задачи.

    Если задача отмечается выполненной:
    - устанавливается completed_at;
    - при наличии значения actual_minutes оно сохраняется.

    Если задача помечается невыполненной:
    - completed_at сбрасывается;
    - actual_minutes очищается.
    """
    task = get_task_by_id(db, task_id, user)

    task.is_completed = data.is_completed

    if data.is_completed:
        task.completed_at = datetime.now(UTC)
        if data.actual_minutes is not None:
            task.actual_minutes = data.actual_minutes
    else:
        task.completed_at = None
        task.actual_minutes = None

    db.commit()
    db.refresh(task)

    return task
