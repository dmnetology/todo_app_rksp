from pydantic import BaseModel, Field

from app.schemas.user import UserRead


class UserRegister(BaseModel):
    """Регистрация: логин — адрес электронной почты (ФТ 1)."""

    login: str = Field(max_length=100)
    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    password: str = Field(min_length=8)


class UserLogin(BaseModel):
    login: str
    password: str


class Token(BaseModel):
    """Пара токенов (контур работ №4–№5)."""

    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class UserLoginResponse(Token):
    """Пара + карточка пользователя сразу после входа."""

    user: "UserRead"


class RefreshRequest(BaseModel):
    refresh_token: str
