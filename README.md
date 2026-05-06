# Healthcare Hospital Management API

Complete FastAPI backend for the Advanced Backend & Feature Engineering assignment.

## Features

- JWT authentication
- Password hashing with bcrypt
- Forgot/reset password with token
- RBAC roles: `Admin`, `Doctor`, `Patient`
- Doctor list and patient list APIs
- Appointments linked with doctor and patient details
- Appointment status: `Pending`, `Approved`, `Rejected`, `Completed`
- Prevent doctor double booking
- Validate appointment time slots
- Search doctors by name/specialization
- Filter appointments by date, status, user
- Pagination and sorting
- Clean structure: routers, models, schemas, services, utils
- File upload validation and metadata table
- BackgroundTasks usage
- Standard response format
- Global exception handling
- Basic pytest tests

## Setup

```bash
cd healthcare
python -m venv venv
venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Swagger docs:

```text
http://127.0.0.1:8000/docs
```

## Main APIs

- `POST /auth/register`
- `POST /auth/login`
- `POST /auth/forgot-password`
- `POST /auth/reset-password`
- `GET /users/me`
- `GET /users/doctors`
- `GET /users/patients`
- `POST /appointments`
- `GET /appointments`
- `PATCH /appointments/{appointment_id}/status`
- `POST /files/upload`

## Example Doctor

```json
{
  "name": "Dr Ravi",
  "email": "ravi@example.com",
  "password": "secret123",
  "role": "Doctor",
  "specialization": "Cardiology"
}
```

## Example Patient

```json
{
  "name": "Patient One",
  "email": "patient@example.com",
  "password": "secret123",
  "role": "Patient"
}
```

## Run Tests

```bash
pytest
```
