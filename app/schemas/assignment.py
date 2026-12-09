from datetime import datetime

from pydantic import BaseModel

from app.models.assignment import AssignmentStatus


class AssignmentCreate(BaseModel):
    """Создание поручения: задача, группа контекста и исполнитель."""

    task_id: int
    group_id: int
    executor_id: int
    due_date: datetime | None = None


class AssignmentStatusUpdate(BaseModel):
    """Смена статуса с валидацией переходов (таблица 1.2 работы №10)."""

    status: AssignmentStatus


class AssignmentRead(BaseModel):
    """Карточка поручения (без паролей и чужих данных)."""

    id: int
    task_id: int
    group_id: int
    executor_id: int
    status: AssignmentStatus
    assigned_at: datetime
    due_date: datetime | None = None

    model_config = {
        "from_attributes": True,
    }
