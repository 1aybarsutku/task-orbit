from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.models.user import User
from app.repositories import user_repo
from app.schemas.user import UserInvite, UserRoleUpdate
from app.services.activity_service import log_action
from app.services.common import ensure_role, get_user_or_404
from app.services.notification_service import create_notification


def invite_user(db: Session, *, tenant_id: int, actor: User, payload: UserInvite) -> User:
    if user_repo.get_by_email(db, payload.email):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered")

    user = User(
        full_name=payload.full_name,
        email=payload.email,
        password=hash_password(payload.password),
        tenant_id=tenant_id,
        role=ensure_role(payload.role),
    )
    created_user = user_repo.create(db, user)
    log_action(
        db,
        user_id=actor.id,
        tenant_id=tenant_id,
        action="USER_INVITED",
        entity_type="user",
        entity_id=created_user.id,
        details=f"{actor.full_name} invited {created_user.email}",
    )
    create_notification(
        db,
        user_id=created_user.id,
        tenant_id=tenant_id,
        title="Workspace invitation",
        message=f"You were invited to the workspace as {created_user.role}.",
    )
    return created_user


def list_users(db: Session, tenant_id: int) -> list[User]:
    return user_repo.list_by_tenant(db, tenant_id)


def update_role(db: Session, *, tenant_id: int, actor: User, user_id: int, payload: UserRoleUpdate) -> User:
    user = get_user_or_404(db, tenant_id, user_id)
    user.role = ensure_role(payload.role)
    db.commit()
    db.refresh(user)
    log_action(
        db,
        user_id=actor.id,
        tenant_id=tenant_id,
        action="USER_ROLE_UPDATED",
        entity_type="user",
        entity_id=user.id,
        details=f"{actor.full_name} set role to {user.role}",
    )
    return user


def delete_user(db: Session, *, tenant_id: int, actor: User, user_id: int) -> None:
    user = get_user_or_404(db, tenant_id, user_id)
    if actor.id == user.id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="You cannot delete yourself")
    log_action(
        db,
        user_id=actor.id,
        tenant_id=tenant_id,
        action="USER_DELETED",
        entity_type="user",
        entity_id=user.id,
        details=f"{actor.full_name} removed {user.email}",
    )
    user_repo.delete(db, user)
