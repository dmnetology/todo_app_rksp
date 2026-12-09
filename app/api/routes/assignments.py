from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.database import get_db
from app.models.user import User
from app.models.assignment import AssignmentStatus
from app.schemas.assignment import AssignmentCreate, AssignmentRead, AssignmentStatusUpdate
from app.services.assignment_service import (
    create_assignment,
    list_assignments,
    update_assignment_status,
)

router = APIRouter(prefix="/assignments", tags=["assignments"])


@router.get("", response_model=list[AssignmentRead])
def read_assignments(
    status: AssignmentStatus | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Поручения текущего пользователя (исполнитель или создатель групп)."""
    return list_assignments(db=db, user=current_user, status=status)


@router.post("", response_model=AssignmentRead, status_code=201)
def create_new_assignment(
    payload: AssignmentCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Поручить задачу участнику своей группы (бизнес-операция, листинг А.2)."""
    return create_assignment(
        db=db,
        user=current_user,
        task_id=payload.task_id,
        group_id=payload.group_id,
        executor_id=payload.executor_id,
        due_date=payload.due_date,
    )


@router.patch("/{assignment_id}/status", response_model=AssignmentRead)
def change_assignment_status(
    assignment_id: int,
    payload: AssignmentStatusUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Смена статуса поручения с валидацией переходов (по образцу PATCH статуса задачи)."""
    return update_assignment_status(
        db=db, user=current_user, assignment_id=assignment_id, new_status=payload.status
    )
