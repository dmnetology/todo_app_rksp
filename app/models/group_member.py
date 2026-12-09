from datetime import datetime
from enum import Enum

from sqlalchemy import DateTime, ForeignKey, Index
from sqlalchemy import Enum as SqlEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base


class MemberKind(str, Enum):
    """Роль участника внутри группы."""

    organizer = "organizer"
    member = "member"


class GroupMember(Base):
    """Ассоциативная ORM-модель «Участник группы».

    Разрешает связь M:N «Пользователь — Группа» и хранит атрибуты участия.
    Первичный ключ составной: пара (group_id, user_id).
    """

    __tablename__ = "group_members"

    group_id: Mapped[int] = mapped_column(
        ForeignKey("task_groups.id", ondelete="CASCADE"), primary_key=True
    )
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )

    # Внутригрупповая роль участника (organizer или member).
    kind: Mapped[MemberKind] = mapped_column(
        SqlEnum(MemberKind), default=MemberKind.member, nullable=False
    )

    # Дата присоединения к группе.
    joined_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )

    # Индекс по участнику — имя из шага 4 SQL-схемы работы №2.
    __table_args__ = (
        Index("idx_members_user", "user_id"),
    )

    group = relationship("TaskGroup", back_populates="members")
    user = relationship("User", back_populates="memberships")
