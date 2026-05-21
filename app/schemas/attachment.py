from datetime import datetime

from pydantic import BaseModel, ConfigDict


class AttachmentCreate(BaseModel):
    task_id: int
    file_name: str
    file_url: str
    file_size: int = 0


class AttachmentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    task_id: int
    file_name: str
    file_url: str
    file_size: int
    tenant_id: int
    uploader_id: int
    created_at: datetime
