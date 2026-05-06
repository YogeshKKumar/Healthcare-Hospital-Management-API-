from typing import Set

from pydantic import BaseModel


class Settings(BaseModel):
    app_name: str = "Healthcare Hospital Management API"
    database_url: str = "sqlite:///./hospital.db"
    secret_key: str = "change-this-secret-key"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    reset_token_expire_minutes: int = 15
    upload_dir: str = "uploads"
    max_upload_size: int = 2 * 1024 * 1024
    allowed_upload_types: Set[str] = {"image/png", "image/jpeg", "application/pdf"}


settings = Settings()
