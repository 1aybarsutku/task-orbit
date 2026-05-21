from sqlalchemy.orm import Session

from app.models.tenant import Tenant


def create(db: Session, tenant: Tenant) -> Tenant:
    db.add(tenant)
    db.commit()
    db.refresh(tenant)
    return tenant


def get_by_id(db: Session, tenant_id: int) -> Tenant | None:
    return db.query(Tenant).filter(Tenant.id == tenant_id).first()


def get_by_slug(db: Session, slug: str) -> Tenant | None:
    return db.query(Tenant).filter(Tenant.slug == slug).first()


def list_all(db: Session) -> list[Tenant]:
    return db.query(Tenant).order_by(Tenant.created_at.desc()).all()


def delete(db: Session, tenant: Tenant) -> None:
    db.delete(tenant)
    db.commit()
