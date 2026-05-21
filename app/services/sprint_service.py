from datetime import date

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.sprint import Sprint
from app.models.user import User
from app.repositories import sprint_repo
from app.schemas.sprint import SprintCreate
from app.services.activity_service import log_action
from app.services.common import get_project_or_404, get_sprint_or_404


def create_sprint(db: Session, *, tenant_id: int, actor: User, payload: SprintCreate) -> Sprint:
    get_project_or_404(db, tenant_id, payload.project_id)
    sprint = sprint_repo.create(
        db,
        Sprint(
            name=payload.name,
            goal=payload.goal,
            project_id=payload.project_id,
            tenant_id=tenant_id,
            created_by=actor.id,
            planned_start_date=payload.planned_start_date,
            planned_end_date=payload.planned_end_date,
        ),
    )
    log_action(
        db,
        user_id=actor.id,
        tenant_id=tenant_id,
        action="SPRINT_CREATED",
        entity_type="sprint",
        entity_id=sprint.id,
        details=sprint.name,
    )
    return sprint


def list_sprints(db: Session, tenant_id: int) -> list[Sprint]:
    return sprint_repo.list_by_tenant(db, tenant_id)


def start_sprint(db: Session, *, tenant_id: int, actor: User, sprint_id: int) -> Sprint:
    sprint = get_sprint_or_404(db, tenant_id, sprint_id)
    if sprint.status == "completed":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Completed sprint cannot be restarted")
    sprint.status = "active"
    sprint.start_date = sprint.start_date or date.today()
    db.commit()
    db.refresh(sprint)
    log_action(
        db,
        user_id=actor.id,
        tenant_id=tenant_id,
        action="SPRINT_STARTED",
        entity_type="sprint",
        entity_id=sprint.id,
        details=sprint.name,
    )
    return sprint


def end_sprint(db: Session, *, tenant_id: int, actor: User, sprint_id: int) -> Sprint:
    sprint = get_sprint_or_404(db, tenant_id, sprint_id)
    sprint.status = "completed"
    sprint.end_date = date.today()
    db.commit()
    db.refresh(sprint)
    log_action(
        db,
        user_id=actor.id,
        tenant_id=tenant_id,
        action="SPRINT_COMPLETED",
        entity_type="sprint",
        entity_id=sprint.id,
        details=sprint.name,
    )
    return sprint
