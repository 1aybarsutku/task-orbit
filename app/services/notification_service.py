from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.notification import Notification
from app.repositories import notification_repo


def create_notification(db: Session, *, user_id: int, tenant_id: int, title: str, message: str) -> Notification:
    return notification_repo.create(
        db,
        Notification(
            user_id=user_id,
            tenant_id=tenant_id,
            title=title,
            message=message,
        ),
    )


def get_notifications(db: Session, *, tenant_id: int, user_id: int) -> list[Notification]:
    return notification_repo.list_for_user(db, tenant_id, user_id)


def mark_as_read(db: Session, *, tenant_id: int, notification_id: int) -> Notification:
    notification = notification_repo.get_by_id(db, tenant_id, notification_id)
    if not notification:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Notification not found")
    notification.is_read = True
    db.commit()
    db.refresh(notification)
    return notification
