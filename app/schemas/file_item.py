from datetime import datetime
from pydantic import BaseModel, ConfigDict


class FileItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    file_name: str
    file_path: str
    file_size: int
    note: str | None = None
    from_user_id: int
    to_user_id: int | None = None
    project_id: int | None = None
    sprint_id: int | None = None
    task_id: int | None = None
    tenant_id: int
    created_by: int
    created_at: datetime