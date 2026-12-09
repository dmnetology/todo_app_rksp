from sqlalchemy.exc import IntegrityError
from sqlalchemy import asc, or_
from sqlalchemy.orm import Session
from datetime import datetime, timezone

from app.core.events import notify_assignment_event
from app.core.exceptions import (
    BusinessError,
    ConflictError,
    InvalidTransitionError,
    NotFoundError,
)
from app.models.assignment import Assignment, AssignmentStatus
from app.models.task import Task
from app.models.task_group import TaskGroup
from app.models.group_member import GroupMember
from app.models.user import User

# Направленные переходы статуса (таблица 1.2): терминальные статусы —
# переходов нет: пустое множество.
ALLOWED_TRANSITIONS: dict[str, set[str]] = {
    AssignmentStatus.assigned: {AssignmentStatus.in_progress, AssignmentStatus.rejected},
    AssignmentStatus.in_progress: {AssignmentStatus.done, AssignmentStatus.rejected},
    AssignmentStatus.done: set(),
    AssignmentStatus.rejected: set(),
}


def create_assignment(
    db: Session, user: User, task_id: int, group_id: int, executor_id: int,
    due_date: datetime | None = None,
):
    """Бизнес-операция «поручить задачу участнику группы» (1.1).

    Валидация — до изменений; всё — в одной транзакции;
    конфликт уникальности uq_task_executor — ConflictError (409).
    """
    # 1. Задача владельца (изоляция работ №4–№5).
    task = db.query(Task).filter(Task.id == task_id, Task.owner_id == user.id).first()
    if not task:
        raise NotFoundError("Task", task_id)

    # 2. Группа владельца.
    group = db.query(TaskGroup).filter(
        TaskGroup.id == group_id, TaskGroup.creator_id == user.id
    ).first()
    if not group:
        raise NotFoundError("TaskGroup", group_id)

    # 3. Исполнитель состоит в группе.
    membership = db.query(GroupMember).filter(
        GroupMember.user_id == executor_id,
        GroupMember.group_id == group_id,
    ).first()
    if not membership:
        raise BusinessError("Executor is not a member of the group")

    assignment = Assignment(
        task_id=task.id,
        group_id=group.id,
        executor_id=executor_id,
        due_date=due_date,
    )
    try:
        db.add(assignment)
        db.commit()
    except IntegrityError:
        # Race condition на дубликате: страховка БД uq_task_executor (2.2).
        db.rollback()
        raise ConflictError(
            "executor_id", "Assignment already exists for this task and executor"
        )

    # Побочный эффект — ПОСЛЕ commit (слайд 13): уведомление исполнителю.
    notify_assignment_event(
        user_id=executor_id,
        event="assignment.created",
        payload={"assignment_id": assignment.id, "task_id": task.id},
    )
    return assignment


def update_assignment_status(
    db: Session, user: User, assignment_id: int, new_status: AssignmentStatus
):
    """Бизнес-операция «смена статуса поручения» с валидацией переходов (1.2).

    Пессимистичная блокировка строки поручения (2.1): вторая параллельная
    операция ждёт commit первой и видит актуальный статус.
    """
    # Блокировка строки до конца транзакции (SELECT ... FOR UPDATE).
    assignment = (
        db.query(Assignment).filter(Assignment.id == assignment_id).with_for_update().first()
    )
    if not assignment:
        db.rollback()
        raise NotFoundError("Assignment", assignment_id)

    # Права: сам исполнитель либо создатель группы поручения.
    group = db.query(TaskGroup).filter(TaskGroup.id == assignment.group_id).first()
    if user.id != assignment.executor_id and user.id != group.creator_id:
        db.rollback()
        raise NotFoundError("Assignment", assignment_id)   # чужое не выдаётся

    # Валидация перехода — под блокировкой, до каскада.
    if new_status not in ALLOWED_TRANSITIONS[assignment.status]:
        db.rollback()
        raise InvalidTransitionError("assignment", assignment.status, new_status)

    # Каскадное изменение: done помечает задачу выполненной — атомарно.
    if new_status == AssignmentStatus.done:
        task = db.query(Task).filter(Task.id == assignment.task_id).first()
        task.is_completed = True
        task.completed_at = datetime.now(timezone.utc)

    assignment.status = new_status
    db.commit()

    # Уведомление — после commit: исполнителю либо создателю группы
    # (у того, кто не автор операции).
    observer_id = (
        assignment.executor_id
        if user.id != assignment.executor_id
        else group.creator_id
    )
    notify_assignment_event(
        user_id=observer_id,
        event="assignment.status_changed",
        payload={
            "assignment_id": assignment.id,
            "task_id": assignment.task_id,
            "status": new_status,
        },
    )
    return assignment


def list_assignments(db: Session, user: User, status: AssignmentStatus | None = None):
    """Поручения пользователя: как исполнителя либо создателя групп."""
    query = (
        db.query(Assignment)
        .join(TaskGroup, TaskGroup.id == Assignment.group_id)
        .filter(
            or_(Assignment.executor_id == user.id, TaskGroup.creator_id == user.id)
        )
    )
    if status is not None:
        query = query.filter(Assignment.status == status)
    return query.order_by(asc(Assignment.assigned_at)).all()
