from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base


class User(Base):
    """
    ORM-модель пользователя приложения.

    Класс описывает таблицу users в базе данных.
    Каждый объект User соответствует одной записи в таблице пользователей.
    """

    # Название таблицы в базе данных
    __tablename__ = "users"

    # Индекс по логину — имя из шага 4 SQL-схемы работы №2.
    __table_args__ = (
        Index("idx_users_login", "login"),
    )

    # Уникальный идентификатор пользователя.
    #
    # primary_key=True делает поле первичным ключом таблицы.
    # index=True создаёт индекс для ускорения поиска по id.
    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    # Имя пользователя.
    #
    # String(100) ограничивает длину строки до 100 символов.
    # nullable=False означает, что поле обязательно для заполнения.
    first_name: Mapped[str] = mapped_column(String(100), nullable=False)

    # Фамилия пользователя.
    #
    # Также обязательное поле с максимальной длиной 100 символов.
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)

    # Логин пользователя — адрес электронной почты.
    #
    # Используется для авторизации в приложении.
    # unique=True запрещает создавать двух пользователей
    # с одинаковым логином.
    login: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        nullable=False,
    )

    # Хэшированный пароль пользователя.
    #
    # В базе данных нельзя хранить пароль в открытом виде.
    # Вместо этого сохраняется результат хэширования пароля.
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)

    # Роль пользователя — FK к справочнику roles (листинг А.1).
    role_id: Mapped[int] = mapped_column(ForeignKey("roles.id"), nullable=False)

    # Дата регистрации.
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )

    # Задачи владельца — связь «один ко многим».
    #
    # cascade="all, delete-orphan" означает: задачи удаляются
    # вместе с их владельцем.
    tasks = relationship(
        "Task",
        back_populates="owner",
        cascade="all, delete-orphan",
    )

    # Роль пользователя (N:1, users.role_id).
    role = relationship("Role", back_populates="users")

    # Связи совместного контура — по образцу пары owner/tasks:
    # группы, созданные пользователем; участия в группах; поручения исполнителя.
    owned_groups = relationship("TaskGroup", back_populates="creator")
    memberships = relationship("GroupMember", back_populates="user")
    assignments = relationship("Assignment", back_populates="executor")
