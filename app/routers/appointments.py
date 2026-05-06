from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.dependencies import get_current_user, require_roles
from app.models.appointment import AppointmentStatus
from app.models.user import User, UserRole
from app.schemas.appointment import AppointmentCreate, AppointmentOut, AppointmentUpdateStatus
from app.services.appointment_service import create_appointment, list_appointments, update_status
from app.utils.responses import success_response

router = APIRouter(prefix="/appointments", tags=["Appointments"])


@router.post("")
def book_appointment(payload: AppointmentCreate, db: Session = Depends(get_db), current_user: User = Depends(require_roles(UserRole.patient))):
    appointment = create_appointment(db, payload, current_user)
    return success_response(AppointmentOut.model_validate(appointment).model_dump(), "Appointment created successfully")


@router.get("")
def appointments(date: Optional[datetime] = None, status: Optional[AppointmentStatus] = None, user_id: Optional[int] = None, page: int = Query(1, ge=1), limit: int = Query(10, ge=1, le=100), sort_by: str = "appointment_time", order: str = Query("asc", pattern="^(asc|desc)$"), db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    items, total = list_appointments(db, current_user, date, status, user_id, page, limit, sort_by, order)
    data = {"items": [AppointmentOut.model_validate(item).model_dump() for item in items], "total": total, "page": page, "limit": limit}
    return success_response(data, "Appointments fetched successfully")


@router.patch("/{appointment_id}/status")
def change_status(appointment_id: int, payload: AppointmentUpdateStatus, db: Session = Depends(get_db), current_user: User = Depends(require_roles(UserRole.admin, UserRole.doctor))):
    appointment = update_status(db, appointment_id, payload.status, current_user)
    return success_response(AppointmentOut.model_validate(appointment).model_dump(), "Appointment status updated successfully")
