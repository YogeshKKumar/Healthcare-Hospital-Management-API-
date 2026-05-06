from typing import Optional

from sqlalchemy import asc, desc, or_
from sqlalchemy.orm import Session

from app.models.user import User, UserRole


def list_doctors(db: Session, search: Optional[str], specialization: Optional[str], page: int, limit: int, sort_by: str, order: str):
    query = db.query(User).filter(User.role == UserRole.doctor)
    if search:
        pattern = f"%{search}%"
        query = query.filter(or_(User.name.ilike(pattern), User.specialization.ilike(pattern)))
    if specialization:
        query = query.filter(User.specialization.ilike(f"%{specialization}%"))
    total = query.count()
    sort_column = getattr(User, sort_by, User.id)
    items = query.order_by(desc(sort_column) if order == "desc" else asc(sort_column)).offset((page - 1) * limit).limit(limit).all()
    return items, total


def list_patients(db: Session, search: Optional[str], page: int, limit: int, sort_by: str, order: str):
    query = db.query(User).filter(User.role == UserRole.patient)
    if search:
        pattern = f"%{search}%"
        query = query.filter(or_(User.name.ilike(pattern), User.email.ilike(pattern)))
    total = query.count()
    sort_column = getattr(User, sort_by, User.id)
    items = query.order_by(desc(sort_column) if order == "desc" else asc(sort_column)).offset((page - 1) * limit).limit(limit).all()
    return items, total
