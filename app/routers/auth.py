from fastapi import APIRouter, BackgroundTasks, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.user import ForgotPasswordRequest, ResetPasswordRequest, TokenOut, UserCreate, UserLogin, UserOut
from app.services.auth_service import authenticate_user, create_password_reset_token, register_user, reset_password
from app.utils.responses import success_response

router = APIRouter(prefix="/auth", tags=["Authentication"])


def send_reset_token(email: str, token: str) -> None:
    print(f"Password reset token for {email}: {token}")


@router.post("/register")
def register(payload: UserCreate, db: Session = Depends(get_db)):
    user = register_user(db, payload)
    return success_response(UserOut.model_validate(user).model_dump(), "User registered successfully")


@router.post("/login")
def login(payload: UserLogin, db: Session = Depends(get_db)):
    token = authenticate_user(db, payload)
    return success_response(TokenOut(access_token=token).model_dump(), "Login successful")


@router.post("/forgot-password")
def forgot_password(payload: ForgotPasswordRequest, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    token = create_password_reset_token(db, payload.email)
    background_tasks.add_task(send_reset_token, payload.email, token)
    return success_response({"reset_token": token}, "Password reset token generated")


@router.post("/reset-password")
def reset(payload: ResetPasswordRequest, db: Session = Depends(get_db)):
    reset_password(db, payload)
    return success_response(message="Password reset successfully")
