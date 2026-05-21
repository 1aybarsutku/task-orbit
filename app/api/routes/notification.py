from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.user import User
from app.schemas.notification import NotificationOut
from app.services.notification_service import get_notifications, mark_as_read


router = APIRouter(prefix="/notifications", tags=["Notifications"])


@router.get("/", response_model=list[NotificationOut])
def list_all(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return get_notifications(db, tenant_id=user.tenant_id, user_id=user.id)


@router.put("/{notification_id}/read", response_model=NotificationOut)
def read(
    notification_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return mark_as_read(db, tenant_id=user.tenant_id, notification_id=notification_id)
