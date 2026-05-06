from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field

from app.models.appointment import AppointmentStatus
from app.schemas.user import UserOut


class AppointmentCreate(BaseModel):
    doctor_id: int
    appointment_time: datetime
    reason: Optional[str] = Field(default=None, max_length=255)


class AppointmentUpdateStatus(BaseModel):
    status: AppointmentStatus


class AppointmentOut(BaseModel):
    id: int
    patient_id: int
    doctor_id: int
    appointment_time: datetime
    reason: Optional[str] = None
    status: AppointmentStatus
    patient: UserOut
    doctor: UserOut

    model_config = {"from_attributes": True}
