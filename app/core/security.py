from datetime import datetime, timedelta

from jose import jwt
from passlib.context import CryptContext

from app.core.config import settings

# Хэширование паролей — bcrypt (слайд 6): соль автоматически,
# вычисление медленное по дизайну, стоимость адаптивна.
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """Хэш пароля для хранения (hashed_password модели работы №3)."""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Проверка пароля против хэша при логине."""
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(login: str, role: str) -> str:
    """Access-токен: sub — логин (адрес электронной почты, ФТ 1),
    role — вид роли справочника; срок — Settings."""
    expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    payload = {"sub": login, "role": role, "exp": expire}
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def create_refresh_token(login: str) -> str:
    """Refresh-токен (контур работ №4–№5): долгий, без роли."""
    expire = datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    payload = {"sub": login, "type": "refresh", "exp": expire}
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def decode_token(token: str) -> dict | None:
    """Валидная подпись и срок — payload; иначе None."""
    try:
        return jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
    except jwt.JWTError:
        return None
