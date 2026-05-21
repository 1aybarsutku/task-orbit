from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_tenant, get_current_user, require_role
from app.models.user import User
from app.schemas.user import UserInvite, UserOut, UserRoleUpdate
from app.services.user_service import delete_user, invite_user, list_users, update_role


router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/", response_model=list[UserOut])
def list_all(
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant),
):
    return list_users(db, tenant_id)


@router.post("/invite", response_model=UserOut)
def invite(
    payload: UserInvite,
    db: Session = Depends(get_db),
    actor: User = Depends(require_role(["owner", "admin"])),
):
    return invite_user(db, tenant_id=actor.tenant_id, actor=actor, payload=payload)


@router.put("/{user_id}/role", response_model=UserOut)
def change_role(
    user_id: int,
    payload: UserRoleUpdate,
    db: Session = Depends(get_db),
    actor: User = Depends(require_role(["owner", "admin"])),
):
    return update_role(db, tenant_id=actor.tenant_id, actor=actor, user_id=user_id, payload=payload)


@router.delete("/{user_id}")
def remove_user(
    user_id: int,
    db: Session = Depends(get_db),
    actor: User = Depends(require_role(["owner", "admin"])),
):
    delete_user(db, tenant_id=actor.tenant_id, actor=actor, user_id=user_id)
    return {"message": "User deleted"}
