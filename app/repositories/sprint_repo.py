from sqlalchemy.orm import Session

from app.models.sprint import Sprint


def create(db: Session, sprint: Sprint) -> Sprint:
    db.add(sprint)
    db.commit()
    db.refresh(sprint)
    return sprint


def list_by_tenant(db: Session, tenant_id: int) -> list[Sprint]:
    return db.query(Sprint).filter(Sprint.tenant_id == tenant_id).order_by(Sprint.created_at.desc()).all()


def get_by_id(db: Session, tenant_id: int, sprint_id: int) -> Sprint | None:
    return db.query(Sprint).filter(Sprint.id == sprint_id, Sprint.tenant_id == tenant_id).first()
