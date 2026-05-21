from sqlalchemy.orm import Session

from app.models.project import Project


def create(db: Session, project: Project) -> Project:
    db.add(project)
    db.commit()
    db.refresh(project)
    return project


def list_by_tenant(db: Session, tenant_id: int) -> list[Project]:
    return db.query(Project).filter(Project.tenant_id == tenant_id).order_by(Project.created_at.desc()).all()


def get_by_id(db: Session, tenant_id: int, project_id: int) -> Project | None:
    return db.query(Project).filter(Project.id == project_id, Project.tenant_id == tenant_id).first()


def delete(db: Session, project: Project) -> None:
    db.delete(project)
    db.commit()
