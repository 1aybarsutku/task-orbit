from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator


class TaskCreate(BaseModel):
    title: str
    description: str | None = None
    priority: str = "medium"
    labels: list[str] = Field(default_factory=list)
    due_date: date | None = None

    project_id: int | None = None
    board_id: int | None = None
    sprint_id: int | None = None
    team_id: int | None = None
    assigned_to: int | None = None

    status: str = "backlog"

    @model_validator(mode="after")
    def validate_scope(self):
        if self.project_id is None and self.sprint_id is None:
            raise ValueError("Either project_id or sprint_id must be provided")
        return self


class TaskUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    priority: str | None = None
    labels: list[str] | None = None
    due_date: date | None = None

    sprint_id: int | None = None
    team_id: int | None = None
    assigned_to: int | None = None


class TaskAssign(BaseModel):
    user_id: int | None = None


class TaskStatusUpdate(BaseModel):
    status: str


class TaskOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str | None = None

    status: str
    priority: str
    labels: list[str]
    due_date: date | None = None

    project_id: int | None = None
    board_id: int | None = None
    sprint_id: int | None = None
    team_id: int | None = None

    tenant_id: int
    assigned_to: int | None = None
    created_by: int

    created_at: datetime
    updated_at: datetime
