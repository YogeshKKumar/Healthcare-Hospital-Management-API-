from fastapi import APIRouter, BackgroundTasks, Depends, File, UploadFile
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.file import FileOut
from app.services.file_service import save_upload
from app.utils.responses import success_response

router = APIRouter(prefix="/files", tags=["Files"])


@router.post("/upload")
async def upload_file(background_tasks: BackgroundTasks, file: UploadFile = File(...), db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    metadata = await save_upload(db, file, current_user, background_tasks)
    return success_response(FileOut.model_validate(metadata).model_dump(), "File uploaded successfully")
