from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_tenant, require_role
from app.models.user import User
from app.schemas.task import TaskAssign, TaskCreate, TaskOut, TaskStatusUpdate, TaskUpdate
from app.services.task_service import (
    assign_task,
    create_task,
    delete_task,
    get_task,
    list_tasks,
    update_task,
    update_task_status,
)


router = APIRouter(prefix="/tasks", tags=["Tasks"])


@router.get("/", response_model=list[TaskOut])
def list_all(
    board_id: int | None = Query(default=None),
    project_id: int | None = Query(default=None),
    sprint_id: int | None = Query(default=None),
    team_id: int | None = Query(default=None),
    status: str | None = Query(default=None),
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant),
):
    return list_tasks(
        db,
        tenant_id,
        board_id=board_id,
        project_id=project_id,
        sprint_id=sprint_id,
        team_id=team_id,
        status=status,
    )


@router.get("/{task_id}", response_model=TaskOut)
def get_one(
    task_id: int,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant),
):
    return get_task(db, tenant_id, task_id)


@router.post("/", response_model=TaskOut)
def create(
    payload: TaskCreate,
    db: Session = Depends(get_db),
    actor: User = Depends(require_role(["owner", "admin", "manager", "member"])),
):
    return create_task(
        db,
        tenant_id=actor.tenant_id,
        actor=actor,
        payload=payload,
    )


@router.put("/{task_id}", response_model=TaskOut)
def update(
    task_id: int,
    payload: TaskUpdate,
    db: Session = Depends(get_db),
    actor: User = Depends(require_role(["owner", "admin", "manager", "member"])),
):
    return update_task(
        db,
        tenant_id=actor.tenant_id,
        actor=actor,
        task_id=task_id,
        payload=payload,
    )


@router.delete("/{task_id}")
def delete(
    task_id: int,
    db: Session = Depends(get_db),
    actor: User = Depends(require_role(["owner", "admin", "manager"])),
):
    delete_task(db, tenant_id=actor.tenant_id, actor=actor, task_id=task_id)
    return {"message": "Task deleted"}


@router.put("/{task_id}/assign", response_model=TaskOut)
def assign(
    task_id: int,
    payload: TaskAssign,
    db: Session = Depends(get_db),
    actor: User = Depends(require_role(["owner", "admin", "manager"])),
):
    return assign_task(
        db,
        tenant_id=actor.tenant_id,
        actor=actor,
        task_id=task_id,
        payload=payload,
    )


@router.put("/{task_id}/status", response_model=TaskOut)
def change_status(
    task_id: int,
    payload: TaskStatusUpdate,
    db: Session = Depends(get_db),
    actor: User = Depends(require_role(["owner", "admin", "manager", "member"])),
):
    return update_task_status(
        db,
        tenant_id=actor.tenant_id,
        actor=actor,
        task_id=task_id,
        payload=payload,
    )