from sqlalchemy.orm import Session

from app.models.project import Project
from app.models.user import User
from app.repositories import project_repo
from app.schemas.project import ProjectCreate, ProjectUpdate
from app.services.activity_service import log_action
from app.services.common import get_project_or_404


def create_project(db: Session, *, tenant_id: int, actor: User, payload: ProjectCreate) -> Project:
    project = project_repo.create(
        db,
        Project(
            name=payload.name,
            key=payload.key,
            description=payload.description,
            tenant_id=tenant_id,
            created_by=actor.id,
        ),
    )
    log_action(
        db,
        user_id=actor.id,
        tenant_id=tenant_id,
        action="PROJECT_CREATED",
        entity_type="project",
        entity_id=project.id,
        details=payload.name,
    )
    return project


def list_projects(db: Session, tenant_id: int) -> list[Project]:
    return project_repo.list_by_tenant(db, tenant_id)


def get_project(db: Session, tenant_id: int, project_id: int) -> Project:
    return get_project_or_404(db, tenant_id, project_id)


def update_project(db: Session, *, tenant_id: int, actor: User, project_id: int, payload: ProjectUpdate) -> Project:
    project = get_project_or_404(db, tenant_id, project_id)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(project, field, value)
    db.commit()
    db.refresh(project)
    log_action(
        db,
        user_id=actor.id,
        tenant_id=tenant_id,
        action="PROJECT_UPDATED",
        entity_type="project",
        entity_id=project.id,
        details=project.name,
    )
    return project


def delete_project(db: Session, *, tenant_id: int, actor: User, project_id: int) -> None:
    project = get_project_or_404(db, tenant_id, project_id)
    log_action(
        db,
        user_id=actor.id,
        tenant_id=tenant_id,
        action="PROJECT_DELETED",
        entity_type="project",
        entity_id=project.id,
        details=project.name,
    )
    project_repo.delete(db, project)
