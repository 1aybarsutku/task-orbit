from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user, require_role
from app.models.user import User
from app.schemas.tenant import TenantCreate, TenantOut, TenantUpdate
from app.services.tenant_service import create_tenant, delete_tenant, get_tenant, list_tenants, update_tenant


router = APIRouter(prefix="/tenants", tags=["Tenants"])


@router.post("/", response_model=TenantOut)
def create(payload: TenantCreate, db: Session = Depends(get_db)):
    return create_tenant(db, payload)


@router.get("/", response_model=list[TenantOut])
def list_all(
    db: Session = Depends(get_db),
    user: User = Depends(require_role(["owner", "admin"])),
):
    return list_tenants(db)


@router.get("/{tenant_id}", response_model=TenantOut)
def get(tenant_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if user.tenant_id != tenant_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Cross-tenant access is not allowed")
    return get_tenant(db, tenant_id)


@router.put("/{tenant_id}", response_model=TenantOut)
def update(
    tenant_id: int,
    payload: TenantUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(require_role(["owner"])),
):
    if user.tenant_id != tenant_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Cross-tenant access is not allowed")
    return update_tenant(db, tenant_id, payload)


@router.delete("/{tenant_id}")
def delete(
    tenant_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(require_role(["owner"])),
):
    if user.tenant_id != tenant_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Cross-tenant access is not allowed")
    delete_tenant(db, tenant_id)
    return {"message": "Tenant deleted"}
