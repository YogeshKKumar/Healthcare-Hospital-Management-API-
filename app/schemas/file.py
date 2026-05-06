from datetime import datetime

from pydantic import BaseModel


class FileOut(BaseModel):
    id: int
    owner_id: int
    original_name: str
    stored_name: str
    content_type: str
    size: int
    path: str
    uploaded_at: datetime

    model_config = {"from_attributes": True}
