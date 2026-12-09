from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import require_role
from app.db.database import get_db
from app.models.role import RoleKind
from app.models.user import User
from app.schemas.user import UserRead

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/users", response_model=list[UserRead])
def list_users(
    current_user: User = Depends(require_role(RoleKind.admin)),
    db: Session = Depends(get_db),
):
    """Учётные записи — для управления администратором."""
    return db.query(User).all()
