from pydantic import BaseModel


class RoleRead(BaseModel):
    """Вид роли справочника roles (user/organizer/admin)."""

    kind: str

    model_config = {
        "from_attributes": True,
    }


class UserRead(BaseModel):
    """
    Pydantic-схема ответа с данными пользователя.

    Эта схема используется, когда приложение возвращает данные пользователя
    клиенту.

    Здесь нет поля password или hashed_password.
    Это сделано специально, чтобы не отдавать пароль или его хэш наружу
    через API-ответ.
    """

    id: int
    first_name: str
    last_name: str
    login: str
    role: RoleRead

    model_config = {
        "from_attributes": True,
    }
