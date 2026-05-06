from fastapi import FastAPI

from app.core.database import Base, engine
from app.core.exceptions import register_exception_handlers
from app.models import appointment, file, user
from app.routers import appointments, auth, files, users
from app.utils.responses import success_response

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Healthcare Hospital Management API",
    description="FastAPI backend with JWT, RBAC, doctors, patients, appointments, files, and tests.",
    version="1.0.0",
)

register_exception_handlers(app)
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(appointments.router)
app.include_router(files.router)


@app.get("/")
def root():
    return success_response({"docs": "/docs", "health": "/health"}, "Healthcare API is running")


@app.get("/health")
def health():
    return success_response({"status": "ok"}, "Healthy")
