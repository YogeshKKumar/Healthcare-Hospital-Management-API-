from collections.abc import Callable

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.exceptions import AppError
from app.models.user import User, UserRole
from app.utils.security import decode_token


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    try:
        data = decode_token(token)
    except ValueError as exc:
        raise AppError(str(exc), 401) from exc
    user = db.get(User, int(data["sub"]))
    if not user or not user.is_active:
        raise AppError("User not found or inactive", 401)
    return user


def require_roles(*roles: UserRole) -> Callable:
    def checker(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in roles:
            raise AppError("You do not have permission to access this resource", 403)
        return current_user

    return checker
