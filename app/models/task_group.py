from datetime import datetime
from enum import Enum

from sqlalchemy import DateTime, ForeignKey, String
from sqlalchemy import Enum as SqlEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base


class GroupKind(str, Enum):
    """Тип группы совместного планирования: семья, учебная группа, рабочий отдел."""

    family = "family"
    study = "study"
    work = "work"


class TaskGroup(Base):
    """ORM-модель группы совместного планирования.

    Совместные списки дел: семьи, учебной или рабочей группы.
    """

    __tablename__ = "task_groups"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    # Название группы, например «Дом Ивановых».
    name: Mapped[str] = mapped_column(String(100), nullable=False)

    # Тип группы.
    kind: Mapped[GroupKind] = mapped_column(SqlEnum(GroupKind), nullable=False)

    # Создатель группы.
    creator_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )

    # Создатель группы (1:N).
    creator = relationship("User", back_populates="owned_groups")

    # Участники через ассоциативную сущность GroupMember (M:N).
    members = relationship(
        "GroupMember", back_populates="group", cascade="all, delete-orphan"
    )

    # Поручения, выданные в контексте этой группы.
    assignments = relationship("Assignment", back_populates="group")
