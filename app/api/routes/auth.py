from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.api.deps import get_current_user
from app.db.database import get_db
from app.models.user import User
from app.models.role import Role, RoleKind
from app.schemas.auth import RefreshRequest, Token, UserLogin, UserLoginResponse, UserRegister
from app.schemas.user import UserRead

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserRead, status_code=201)
def register(payload: UserRegister, db: Session = Depends(get_db)):
    """Регистрация: дубликат логина — 409 (формат ошибок работы №5)."""
    if db.query(User).filter(User.login == payload.login).first():
        raise ConflictError("login", "User with this login already exists")
    role = db.query(Role).filter(Role.kind == RoleKind.user).one()  # стартовая роль (п.4 работы №3)
    user = User(
        login=payload.login,
        first_name=payload.first_name,
        last_name=payload.last_name,
        hashed_password=hash_password(payload.password),
        role_id=role.id,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.post("/login", response_model=UserLoginResponse)
def login(payload: UserLogin, db: Session = Depends(get_db)):
    """Вход: одинаковый текст ошибки для «нет логина» и «неверный пароль» —
    защита от перебора (слайд 10)."""
    user = db.query(User).filter(User.login == payload.login).first()
    if user is None or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect login or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    role_value = user.role.kind.value
    return {
        "access_token": create_access_token(user.login, role_value),
        "refresh_token": create_refresh_token(user.login),
        "token_type": "bearer",
        "user": user,
    }


@router.post("/refresh", response_model=Token)
def refresh(payload: RefreshRequest, db: Session = Depends(get_db)):
    """Обновление пары по refresh-токену (контур работ №4–№5)."""
    decoded = decode_token(payload.refresh_token)
    if decoded is None or decoded.get("type") != "refresh":
        raise HTTPException(status_code=401, detail="Invalid refresh token")
    user = db.query(User).filter(User.login == decoded["sub"]).first()
    if user is None:
        raise HTTPException(status_code=401, detail="Invalid refresh token")
    return {
        "access_token": create_access_token(user.login, user.role.kind.value),
        "refresh_token": create_refresh_token(user.login),
        "token_type": "bearer",
    }


@router.get("/me", response_model=UserRead)
def me(current_user: User = Depends(get_current_user)):
    """Данные текущего пользователя (UserRead — без хэша)."""
    return current_user
