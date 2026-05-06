from datetime import datetime, timedelta
from typing import Optional

from sqlalchemy import asc, desc
from sqlalchemy.orm import Session

from app.core.exceptions import AppError
from app.models.appointment import Appointment, AppointmentStatus
from app.models.user import User, UserRole
from app.schemas.appointment import AppointmentCreate


def validate_slot(appointment_time: datetime) -> None:
    if appointment_time.minute not in (0, 30) or appointment_time.second != 0:
        raise AppError("Appointment slot must start on hour or half-hour")
    if appointment_time.hour < 9 or appointment_time.hour >= 18:
        raise AppError("Appointment time must be between 09:00 and 18:00")


def create_appointment(db: Session, payload: AppointmentCreate, patient: User) -> Appointment:
    if patient.role != UserRole.patient:
        raise AppError("Only patients can book appointments", 403)
    doctor = db.get(User, payload.doctor_id)
    if not doctor or doctor.role != UserRole.doctor:
        raise AppError("Doctor not found", 404)

    validate_slot(payload.appointment_time)
    slot_end = payload.appointment_time + timedelta(minutes=30)
    existing = (
        db.query(Appointment)
        .filter(
            Appointment.doctor_id == payload.doctor_id,
            Appointment.appointment_time >= payload.appointment_time,
            Appointment.appointment_time < slot_end,
            Appointment.status.in_([AppointmentStatus.pending, AppointmentStatus.approved]),
        )
        .first()
    )
    if existing:
        raise AppError("Doctor already has an appointment in this slot", 409)

    appointment = Appointment(
        patient_id=patient.id,
        doctor_id=payload.doctor_id,
        appointment_time=payload.appointment_time,
        reason=payload.reason,
    )
    db.add(appointment)
    db.commit()
    db.refresh(appointment)
    return appointment


def list_appointments(db: Session, user: User, date: Optional[datetime], status: Optional[AppointmentStatus], user_id: Optional[int], page: int, limit: int, sort_by: str, order: str):
    query = db.query(Appointment)
    if user.role == UserRole.patient:
        query = query.filter(Appointment.patient_id == user.id)
    elif user.role == UserRole.doctor:
        query = query.filter(Appointment.doctor_id == user.id)
    elif user_id:
        query = query.filter((Appointment.patient_id == user_id) | (Appointment.doctor_id == user_id))

    if date:
        start = datetime(date.year, date.month, date.day)
        query = query.filter(Appointment.appointment_time >= start, Appointment.appointment_time < start + timedelta(days=1))
    if status:
        query = query.filter(Appointment.status == status)

    total = query.count()
    sort_column = getattr(Appointment, sort_by, Appointment.appointment_time)
    items = query.order_by(desc(sort_column) if order == "desc" else asc(sort_column)).offset((page - 1) * limit).limit(limit).all()
    return items, total


def update_status(db: Session, appointment_id: int, status: AppointmentStatus, user: User) -> Appointment:
    appointment = db.get(Appointment, appointment_id)
    if not appointment:
        raise AppError("Appointment not found", 404)
    allowed = user.role == UserRole.admin or (user.role == UserRole.doctor and appointment.doctor_id == user.id)
    if not allowed:
        raise AppError("You cannot update this appointment", 403)
    appointment.status = status
    db.commit()
    db.refresh(appointment)
    return appointment
