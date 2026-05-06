from typing import Dict, Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.dependencies import require_roles
from app.models.user import User, UserRole
from app.schemas.user import UserOut
from app.services.user_service import list_doctors, list_patients
from app.utils.responses import success_response

router = APIRouter(prefix="/users", tags=["Users"])
doctor_cache: Dict[str, dict] = {}


@router.get("/me")
def me(current_user: User = Depends(require_roles(UserRole.admin, UserRole.doctor, UserRole.patient))):
    return success_response(UserOut.model_validate(current_user).model_dump(), "Current user")


@router.get("/doctors")
def doctors(search: Optional[str] = None, specialization: Optional[str] = None, page: int = Query(1, ge=1), limit: int = Query(10, ge=1, le=100), sort_by: str = "id", order: str = Query("asc", pattern="^(asc|desc)$"), db: Session = Depends(get_db)):
    cache_key = f"{search}:{specialization}:{page}:{limit}:{sort_by}:{order}"
    if cache_key in doctor_cache:
        return success_response(doctor_cache[cache_key], "Doctors fetched from cache")
    items, total = list_doctors(db, search, specialization, page, limit, sort_by, order)
    data = {"items": [UserOut.model_validate(item).model_dump() for item in items], "total": total, "page": page, "limit": limit}
    doctor_cache[cache_key] = data
    return success_response(data, "Doctors fetched successfully")


@router.get("/patients")
def patients(search: Optional[str] = None, page: int = Query(1, ge=1), limit: int = Query(10, ge=1, le=100), sort_by: str = "id", order: str = Query("asc", pattern="^(asc|desc)$"), db: Session = Depends(get_db), _: User = Depends(require_roles(UserRole.admin, UserRole.doctor))):
    items, total = list_patients(db, search, page, limit, sort_by, order)
    data = {"items": [UserOut.model_validate(item).model_dump() for item in items], "total": total, "page": page, "limit": limit}
    return success_response(data, "Patients fetched successfully")
