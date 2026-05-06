import os
from uuid import uuid4

from fastapi import BackgroundTasks, UploadFile
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.exceptions import AppError
from app.models.file import FileMetadata
from app.models.user import User


def log_upload(filename: str, email: str) -> None:
    print(f"Uploaded {filename} for {email}")


async def save_upload(db: Session, file: UploadFile, owner: User, background_tasks: BackgroundTasks) -> FileMetadata:
    content = await file.read()
    if file.content_type not in settings.allowed_upload_types:
        raise AppError("Invalid file type. Allowed: PNG, JPG, PDF")
    if len(content) > settings.max_upload_size:
        raise AppError("File too large. Maximum size is 2 MB")

    os.makedirs(settings.upload_dir, exist_ok=True)
    ext = os.path.splitext(file.filename or "upload")[1]
    stored_name = f"{uuid4().hex}{ext}"
    path = os.path.join(settings.upload_dir, stored_name)
    with open(path, "wb") as output:
        output.write(content)

    metadata = FileMetadata(
        owner_id=owner.id,
        original_name=file.filename or stored_name,
        stored_name=stored_name,
        content_type=file.content_type or "application/octet-stream",
        size=len(content),
        path=path,
    )
    db.add(metadata)
    db.commit()
    db.refresh(metadata)
    background_tasks.add_task(log_upload, metadata.original_name, owner.email)
    return metadata
