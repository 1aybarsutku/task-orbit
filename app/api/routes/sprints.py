from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_tenant, require_role
from app.models.sprint import Sprint
from app.models.user import User
from app.schemas.sprint import SprintCreate, SprintOut, SprintUpdate


router = APIRouter(prefix="/sprints", tags=["Sprints"])


def _is_overdue(sprint: Sprint) -> bool:
    return (
        sprint.end_date is not None
        and sprint.status != "completed"
        and date.today() > sprint.end_date
    )


@router.get("/", response_model=list[SprintOut])
def list_sprints(
    board_id: int | None = Query(default=None),
    project_id: int | None = Query(default=None),
    status: str | None = Query(default=None),
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant),
):
    query = db.query(Sprint).filter(Sprint.tenant_id == tenant_id)

    if board_id is not None:
        query = query.filter(Sprint.board_id == board_id)

    if project_id is not None:
        query = query.filter(Sprint.project_id == project_id)

    if status is not None:
        query = query.filter(Sprint.status == status)

    return query.order_by(Sprint.created_at.desc()).all()


@router.get("/{sprint_id}", response_model=SprintOut)
def get_sprint(
    sprint_id: int,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant),
):
    sprint = (
        db.query(Sprint)
        .filter(Sprint.id == sprint_id, Sprint.tenant_id == tenant_id)
        .first()
    )

    if not sprint:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Sprint not found")

    return sprint


@router.post("/", response_model=SprintOut)
def create_sprint(
    payload: SprintCreate,
    db: Session = Depends(get_db),
    actor: User = Depends(require_role(["owner", "admin", "manager"])),
):
    sprint = Sprint(
        name=payload.name,
        goal=payload.goal,
        status=payload.status,
        start_date=payload.start_date,
        end_date=payload.end_date,
        planned_start_date=payload.planned_start_date,
        planned_end_date=payload.planned_end_date,
        duration_days=payload.duration_days,
        board_id=payload.board_id,
        project_id=payload.project_id,
        tenant_id=actor.tenant_id,
        created_by=actor.id,
    )

    db.add(sprint)
    db.commit()
    db.refresh(sprint)
    return sprint


@router.put("/{sprint_id}", response_model=SprintOut)
def update_sprint(
    sprint_id: int,
    payload: SprintUpdate,
    db: Session = Depends(get_db),
    actor: User = Depends(require_role(["owner", "admin", "manager"])),
):
    sprint = (
        db.query(Sprint)
        .filter(Sprint.id == sprint_id, Sprint.tenant_id == actor.tenant_id)
        .first()
    )

    if not sprint:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Sprint not found")

    update_data = payload.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(sprint, field, value)

    db.add(sprint)
    db.commit()
    db.refresh(sprint)
    return sprint


@router.delete("/{sprint_id}")
def delete_sprint(
    sprint_id: int,
    db: Session = Depends(get_db),
    actor: User = Depends(require_role(["owner", "admin"])),
):
    sprint = (
        db.query(Sprint)
        .filter(Sprint.id == sprint_id, Sprint.tenant_id == actor.tenant_id)
        .first()
    )

    if not sprint:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Sprint not found")

    db.delete(sprint)
    db.commit()
    return {"message": "Sprint deleted"}