from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_tenant, require_role
from app.models.project import Project
from app.models.user import User
from app.schemas.project import ProjectCreate, ProjectOut, ProjectUpdate


router = APIRouter(prefix="/projects", tags=["Projects"])


@router.get("/", response_model=list[ProjectOut])
def list_projects(
    search: str | None = Query(default=None),
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant),
):
    query = db.query(Project).filter(Project.tenant_id == tenant_id)

    if search:
        query = query.filter(Project.name.ilike(f"%{search}%"))

    return query.order_by(Project.created_at.desc()).all()


@router.get("/{project_id}", response_model=ProjectOut)
def get_project(
    project_id: int,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant),
):
    project = (
        db.query(Project)
        .filter(Project.id == project_id, Project.tenant_id == tenant_id)
        .first()
    )

    if not project:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Project not found")

    return project


@router.post("/", response_model=ProjectOut)
def create_project(
    payload: ProjectCreate,
    db: Session = Depends(get_db),
    actor: User = Depends(require_role(["owner", "admin", "manager"])),
):
    project = Project(
        name=payload.name,
        key=payload.key,
        description=payload.description,
        status=payload.status,
        planned_sprint_count=payload.planned_sprint_count,
        tenant_id=actor.tenant_id,
        created_by=actor.id,
    )

    db.add(project)
    db.commit()
    db.refresh(project)
    return project


@router.put("/{project_id}", response_model=ProjectOut)
def update_project(
    project_id: int,
    payload: ProjectUpdate,
    db: Session = Depends(get_db),
    actor: User = Depends(require_role(["owner", "admin", "manager"])),
):
    project = (
        db.query(Project)
        .filter(Project.id == project_id, Project.tenant_id == actor.tenant_id)
        .first()
    )

    if not project:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Project not found")

    update_data = payload.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(project, field, value)

    db.add(project)
    db.commit()
    db.refresh(project)
    return project


@router.delete("/{project_id}")
def delete_project(
    project_id: int,
    db: Session = Depends(get_db),
    actor: User = Depends(require_role(["owner", "admin"])),
):
    project = (
        db.query(Project)
        .filter(Project.id == project_id, Project.tenant_id == actor.tenant_id)
        .first()
    )

    if not project:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Project not found")

    db.delete(project)
    db.commit()
    return {"message": "Project deleted"}