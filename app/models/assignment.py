from datetime import datetime
from enum import Enum

from sqlalchemy import DateTime, ForeignKey, Index, UniqueConstraint
from sqlalchemy import Enum as SqlEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base


class AssignmentStatus(str, Enum):
    """Статус поручения исполнителю."""

    assigned = "assigned"        # поручено
    in_progress = "in_progress"  # в работе
    done = "done"                # выполнено
    rejected = "rejected"        # отклонено


class Assignment(Base):
    """Ассоциативная ORM-модель «Поручение».

    Разрешает связь M:N «Задача — Исполнитель»: одну задачу можно
    поручить нескольким участникам группы (совместное выполнение),
    у каждого поручения — собственный статус и срок.
    """

    __tablename__ = "assignments"

    # Одно поручение задачи одному исполнителю не дублируется;
    # индексы — имена из шага 4 SQL-схемы работы №2.
    __table_args__ = (
        UniqueConstraint("task_id", "executor_id", name="uq_task_executor"),
        Index("idx_assignments_task", "task_id"),
        Index("idx_assignments_executor", "executor_id"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    # Поручаемая задача.
    task_id: Mapped[int] = mapped_column(
        ForeignKey("tasks.id", ondelete="CASCADE"), nullable=False
    )

    # Исполнитель — пользователь, которому поручена задача.
    executor_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )

    # Группа, в контексте которой выдано поручение.
    group_id: Mapped[int] = mapped_column(ForeignKey("task_groups.id"), nullable=False)

    status: Mapped[AssignmentStatus] = mapped_column(
        SqlEnum(AssignmentStatus), default=AssignmentStatus.assigned, nullable=False
    )

    assigned_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )

    due_date: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    task = relationship("Task", back_populates="assignments")
    executor = relationship("User", back_populates="assignments")
    group = relationship("TaskGroup", back_populates="assignments")
