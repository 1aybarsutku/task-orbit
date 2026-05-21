from datetime import date, datetime

from pydantic import BaseModel, ConfigDict


class SprintCreate(BaseModel):
    name: str
    goal: str | None = None
    status: str = "planned"

    start_date: date | None = None
    end_date: date | None = None

    planned_start_date: date | None = None
    planned_end_date: date | None = None

    duration_days: int = 14

    board_id: int | None = None
    project_id: int | None = None


class SprintUpdate(BaseModel):
    name: str | None = None
    goal: str | None = None
    status: str | None = None

    start_date: date | None = None
    end_date: date | None = None

    planned_start_date: date | None = None
    planned_end_date: date | None = None

    duration_days: int | None = None

    board_id: int | None = None
    project_id: int | None = None


class SprintOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    goal: str | None = None
    status: str

    start_date: date | None = None
    end_date: date | None = None

    planned_start_date: date | None = None
    planned_end_date: date | None = None

    duration_days: int

    board_id: int | None = None
    project_id: int | None = None

    tenant_id: int
    created_by: int
    created_at: datetime