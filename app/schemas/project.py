from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ProjectCreate(BaseModel):
    name: str
    key: str
    description: str | None = None
    status: str = "active"
    planned_sprint_count: int = 1


class ProjectUpdate(BaseModel):
    name: str | None = None
    key: str | None = None
    description: str | None = None
    status: str | None = None
    planned_sprint_count: int | None = None


class ProjectOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    key: str
    description: str | None = None
    status: str
    planned_sprint_count: int
    tenant_id: int
    created_by: int
    created_at: datetime