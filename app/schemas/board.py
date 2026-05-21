from datetime import datetime

from pydantic import BaseModel, ConfigDict


class BoardCreate(BaseModel):
    name: str
    description: str | None = None
    project_id: int


class BoardUpdate(BaseModel):
    name: str | None = None
    description: str | None = None


class BoardOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str | None = None
    project_id: int
    tenant_id: int
    created_by: int
    created_at: datetime
