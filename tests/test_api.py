from datetime import datetime
from typing import Optional

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.database import Base, get_db
from app.main import app


engine = create_engine("sqlite:///./test_hospital.db", connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


def setup_function():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def register_user(name: str, email: str, role: str, specialization: Optional[str] = None):
    return client.post(
        "/auth/register",
        json={"name": name, "email": email, "password": "secret123", "role": role, "specialization": specialization},
    )


def login(email: str) -> str:
    response = client.post("/auth/login", json={"email": email, "password": "secret123"})
    assert response.status_code == 200
    return response.json()["data"]["access_token"]


def test_register_and_login_patient():
    response = register_user("Patient One", "patient@example.com", "Patient")
    assert response.status_code == 200
    assert login("patient@example.com")


def test_doctor_and_patient_lists():
    register_user("Dr Ravi", "doctor@example.com", "Doctor", "Cardiology")
    register_user("Patient One", "patient@example.com", "Patient")
    doctor_token = login("doctor@example.com")

    doctors = client.get("/users/doctors?search=cardio")
    patients = client.get("/users/patients", headers={"Authorization": f"Bearer {doctor_token}"})

    assert doctors.status_code == 200
    assert doctors.json()["data"]["total"] == 1
    assert patients.status_code == 200
    assert patients.json()["data"]["total"] == 1


def test_appointment_links_doctor_and_patient_and_blocks_double_booking():
    register_user("Dr Ravi", "doctor@example.com", "Doctor", "Cardiology")
    register_user("Patient One", "patient@example.com", "Patient")
    token = login("patient@example.com")

    payload = {"doctor_id": 1, "appointment_time": datetime(2026, 6, 1, 10, 0, 0).isoformat(), "reason": "Fever"}
    first = client.post("/appointments", json=payload, headers={"Authorization": f"Bearer {token}"})
    second = client.post("/appointments", json=payload, headers={"Authorization": f"Bearer {token}"})

    assert first.status_code == 200
    assert first.json()["data"]["doctor"]["email"] == "doctor@example.com"
    assert first.json()["data"]["patient"]["email"] == "patient@example.com"
    assert second.status_code == 409
