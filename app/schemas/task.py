from datetime import datetime

from pydantic import BaseModel, Field, field_validator

from app.models.task import TaskPriority

from app.schemas.category import CategoryRead


class TaskCreate(BaseModel):
    """
    Pydantic-схема для создания задачи.

    Эта схема описывает данные, которые клиент отправляет
    при добавлении новой задачи через API.

    Используется для:
    - валидации входящего JSON;
    - ограничения длины текста;
    - задания значений по умолчанию;
    - генерации OpenAPI-документации.
    """

    title: str = Field(min_length=2, max_length=200)
    description: str | None = None
    category_id: int | None = Field(default=None, ge=1, description="ID категории должен быть положительным")
    priority: TaskPriority = TaskPriority.medium
    due_date: datetime | None = None
    estimated_minutes: int | None = Field(default=None, ge=1, le=1440)

    @field_validator("title")
    @classmethod
    def validate_title(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("Название задачи не может быть пустым")
        if v.strip() != v:
            raise ValueError("Название не должно содержать лишних пробелов")
        if len(v.strip()) < 2:
            raise ValueError("Название должно содержать минимум 2 символа")
        return v.strip()

    @field_validator("due_date")
    @classmethod
    def validate_due_date(cls, v: datetime | None) -> datetime | None:
        if v and v < datetime.now():
            raise ValueError("Дата выполнения не может быть раньше текущей")
        return v



class TaskUpdate(BaseModel):
    """
    Pydantic-схема для обновления задачи.

    Эта схема используется, когда клиент меняет данные уже существующей задачи.

    Все поля сделаны необязательными, чтобы можно было обновлять
    только часть информации.
    """

    title: str | None = Field(default=None, min_length=2, max_length=200)
    description: str | None = None
    category_id: int | None = None
    priority: TaskPriority | None = None
    due_date: datetime | None = None
    estimated_minutes: int | None = Field(default=None, ge=1)


class TaskStatusUpdate(BaseModel):
    """
    Pydantic-схема для изменения статуса задачи.

    Обычно используется в endpoint, который помечает задачу
    выполненной или невыполненной.

    Дополнительно может передаваться фактическое время выполнения.
    """

    is_completed: bool
    actual_minutes: int | None = Field(default=None, ge=1)


class TaskRead(BaseModel):
    """
    Pydantic-схема ответа с задачей.

    Эта схема используется, когда API возвращает данные задачи клиенту.

    В ней содержатся все основные поля задачи, но только в безопасном виде,
    без внутренних ORM-деталей.
    """

    id: int
    title: str
    description: str | None
    is_completed: bool
    priority: TaskPriority
    due_date: datetime | None
    created_at: datetime
    completed_at: datetime | None
    estimated_minutes: int | None
    actual_minutes: int | None
    category_id: int | None
    category: CategoryRead | None = None

    model_config = {
        "from_attributes": True,
    }


class TaskEstimateResponse(BaseModel):
    """
    Pydantic-схема ответа с прогнозом времени выполнения задачи.

    Используется, например, если приложение вычисляет
    предполагаемую длительность задачи на основе её параметров,
    статистики или правил планирования.
    """

    predicted_minutes: int
    source: str


class PaginatedTasks(BaseModel):
    """
    Конверт списка задач: данные + метаданные пагинации.

    Выигрывает от конверта клиент:
    - строит UI пагинации (total_pages);
    - знает общее число задач (total) — не «первые 20 из неизвестно скольких».
    """

    items: list[TaskRead]
    total: int           # всего задач по фильтру
    page: int            # текущая страница (с 1)
    per_page: int        # записей на странице
    total_pages: int     # всего страниц


class PriorityStat(BaseModel):
    priority: TaskPriority
    count: int

class CategoryStat(BaseModel):
    name: str | None
    count: int

class TasksStats(BaseModel):
    total_tasks: int
    completed_tasks: int
    active_tasks: int
    completion_rate: float                     # доля выполненных, 0..1
    planned_minutes: int                       # SUM(estimated)
    actual_minutes: int                        # SUM(actual)
    avg_actual_minutes: float | None           # AVG по выполненным
    by_priority: list[PriorityStat]            # GROUP BY priority
    by_category: list[CategoryStat]            # GROUP BY категория