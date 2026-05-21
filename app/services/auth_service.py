from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import create_access_token, create_refresh_token, decode_refresh_token, hash_password, verify_password
from app.models.user import User
from app.repositories import tenant_repo, user_repo
from app.schemas.auth import LoginRequest, RefreshRequest, RegisterRequest
from app.services.common import ensure_role
from app.services.tenant_service import create_tenant


def register_user(db: Session, data: RegisterRequest) -> User:
    full_name = data.full_name.strip()
    email = data.email.strip().lower()

    if user_repo.get_by_full_name(db, full_name):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Bu isimde biri daha once kaydoldu")

    if user_repo.get_by_email(db, email):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered")

    # Some clients send 0 for "no tenant selected". Treat non-positive values as absent.
    tenant_id = data.tenant_id if data.tenant_id and data.tenant_id > 0 else None

    if tenant_id is not None:
        tenant = tenant_repo.get_by_id(db, tenant_id)
        if not tenant:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tenant not found")
    else:
        tenant_name = (data.tenant_name or "").strip() or f"{full_name}'s Workspace"
        tenant = create_tenant(db, creator_name=data.full_name, name=tenant_name)

    user = User(
        full_name=full_name,
        email=email,
        password=hash_password(data.password),
        tenant_id=tenant.id,
        role=ensure_role(data.role),
    )
    return user_repo.create(db, user)


def login_user(db: Session, data: LoginRequest) -> tuple[str, str, User]:
    user = user_repo.get_by_email(db, data.email)
    if not user or not verify_password(data.password, user.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="User is inactive")

    access_token = create_access_token({"user_id": user.id, "tenant_id": user.tenant_id, "role": user.role})
    refresh_token = create_refresh_token({"user_id": user.id, "tenant_id": user.tenant_id})

    user.refresh_token = refresh_token
    db.commit()
    db.refresh(user)
    return access_token, refresh_token, user


def refresh_access_token(db: Session, payload: RefreshRequest) -> tuple[str, str, User]:
    try:
        token_payload = decode_refresh_token(payload.refresh_token)
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token") from exc

    user = user_repo.get_by_id(db, token_payload.get("tenant_id"), token_payload.get("user_id"))
    if not user or user.refresh_token != payload.refresh_token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Refresh token mismatch")

    access_token = create_access_token({"user_id": user.id, "tenant_id": user.tenant_id, "role": user.role})
    refresh_token = create_refresh_token({"user_id": user.id, "tenant_id": user.tenant_id})
    user.refresh_token = refresh_token
    db.commit()
    db.refresh(user)
    return access_token, refresh_token, user


def logout_user(db: Session, user: User) -> None:
    user.refresh_token = None
    db.commit()
