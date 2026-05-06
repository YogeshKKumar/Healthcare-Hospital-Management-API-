from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.exceptions import AppError
from app.models.user import User, UserRole
from app.schemas.user import ResetPasswordRequest, UserCreate, UserLogin
from app.utils.security import create_token, decode_token, hash_password, verify_password


def register_user(db: Session, payload: UserCreate) -> User:
    if payload.role == UserRole.doctor and not payload.specialization:
        raise AppError("Doctor specialization is required")
    if db.query(User).filter(User.email == payload.email).first():
        raise AppError("Email already registered", 409)

    user = User(
        name=payload.name,
        email=payload.email,
        hashed_password=hash_password(payload.password),
        role=payload.role,
        specialization=payload.specialization,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def authenticate_user(db: Session, payload: UserLogin) -> str:
    user = db.query(User).filter(User.email == payload.email).first()
    if not user or not verify_password(payload.password, user.hashed_password):
        raise AppError("Invalid email or password", 401)
    return create_token(str(user.id), settings.access_token_expire_minutes, {"role": user.role.value})


def create_password_reset_token(db: Session, email: str) -> str:
    user = db.query(User).filter(User.email == email).first()
    if not user:
        raise AppError("User not found", 404)
    return create_token(str(user.id), settings.reset_token_expire_minutes, {"purpose": "password_reset"})


def reset_password(db: Session, payload: ResetPasswordRequest) -> None:
    try:
        data = decode_token(payload.token)
    except ValueError as exc:
        raise AppError(str(exc), 401) from exc
    if data.get("purpose") != "password_reset":
        raise AppError("Invalid reset token")
    user = db.get(User, int(data["sub"]))
    if not user:
        raise AppError("User not found", 404)
    user.hashed_password = hash_password(payload.new_password)
    db.commit()
