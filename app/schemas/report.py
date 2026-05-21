from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ReportAttachmentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    report_id: int
    file_name: str
    file_path: str
    file_size: int
    created_at: datetime


class ReportOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    content: str | None = None

    from_user_id: int
    to_user_id: int

    project_id: int | None = None
    sprint_id: int | None = None
    task_id: int | None = None

    tenant_id: int
    created_by: int
    created_at: datetime