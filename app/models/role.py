from enum import Enum

from sqlalchemy import String
from sqlalchemy import Enum as SqlEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base


class RoleKind(str, Enum):
    """Виды ролей пользователей: обычный пользователь, организатор, администратор."""

    user = "user"
    organizer = "organizer"
    admin = "admin"


class Role(Base):
    """ORM-модель роли пользователя (ER работы №2)."""

    __tablename__ = "roles"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    # Вид роли — уникальный справочник.
    kind: Mapped[RoleKind] = mapped_column(SqlEnum(RoleKind), unique=True, nullable=False)

    # Пояснение роли в системе.
    description: Mapped[str | None] = mapped_column(String(200), nullable=True)

    # Роль принадлежит многим пользователям (1:N).
    users = relationship("User", back_populates="role")
