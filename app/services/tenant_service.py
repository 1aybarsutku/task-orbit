import re

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.tenant import Tenant
from app.repositories import tenant_repo
from app.schemas.tenant import TenantCreate, TenantUpdate


def slugify(value: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", value.strip().lower()).strip("-")
    return slug or "workspace"


def create_tenant(db: Session, data: TenantCreate | None = None, *, creator_name: str | None = None, name: str | None = None) -> Tenant:
    tenant_name = data.name if data else name
    if not tenant_name:
        tenant_name = f"{creator_name or 'New'} Workspace"

    slug = data.slug if data and data.slug else slugify(tenant_name)
    if tenant_repo.get_by_slug(db, slug):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Tenant slug already exists")

    return tenant_repo.create(db, Tenant(name=tenant_name, slug=slug))


def get_tenant(db: Session, tenant_id: int) -> Tenant:
    tenant = tenant_repo.get_by_id(db, tenant_id)
    if not tenant:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tenant not found")
    return tenant


def list_tenants(db: Session) -> list[Tenant]:
    return tenant_repo.list_all(db)


def update_tenant(db: Session, tenant_id: int, payload: TenantUpdate) -> Tenant:
    tenant = get_tenant(db, tenant_id)
    if payload.name is not None:
        tenant.name = payload.name
    if payload.slug is not None:
        existing = tenant_repo.get_by_slug(db, payload.slug)
        if existing and existing.id != tenant.id:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Tenant slug already exists")
        tenant.slug = payload.slug
    db.commit()
    db.refresh(tenant)
    return tenant


def delete_tenant(db: Session, tenant_id: int) -> None:
    tenant = get_tenant(db, tenant_id)
    tenant_repo.delete(db, tenant)
