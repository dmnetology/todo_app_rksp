from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.security import decode_token
from app.db.database import get_db
from app.models.user import User
from app.models.role import RoleKind

# Схема Swagger: токен из заголовка Authorization: Bearer <token>.
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    """Пользователь из access-токена; 401 без валидной подписи (контур №4)."""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    payload = decode_token(token)
    if payload is None or payload.get("sub") is None:
        raise credentials_exception
    user = db.query(User).filter(User.login == payload["sub"]).first()
    if user is None:
        raise credentials_exception
    return user


# Иерархия ролей справочника работы №2: user < organizer < admin.
ROLE_HIERARCHY: dict[RoleKind, int] = {
    RoleKind.user: 0,
    RoleKind.organizer: 1,
    RoleKind.admin: 2,
}


def require_role(required: RoleKind):
    """Фабрика зависимостей «роль не ниже требуемой» (слайд 12).

    require_role(RoleKind.admin) — только администратор (ФТ 13);
    require_role(RoleKind.user) — любой авторизованный.
    """
    def role_checker(current_user: User = Depends(get_current_user)) -> User:
        user_level = ROLE_HIERARCHY.get(current_user.role.kind, 0)
        if user_level < ROLE_HIERARCHY[required]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Requires role {required.value} or higher",
            )
        return current_user
    return role_checker
