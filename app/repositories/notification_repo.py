from sqlalchemy.orm import Session

from app.models.notification import Notification


def create(db: Session, notification: Notification) -> Notification:
    db.add(notification)
    db.commit()
    db.refresh(notification)
    return notification


def list_for_user(db: Session, tenant_id: int, user_id: int) -> list[Notification]:
    return (
        db.query(Notification)
        .filter(Notification.tenant_id == tenant_id, Notification.user_id == user_id)
        .order_by(Notification.created_at.desc())
        .all()
    )


def get_by_id(db: Session, tenant_id: int, notification_id: int) -> Notification | None:
    return db.query(Notification).filter(Notification.id == notification_id, Notification.tenant_id == tenant_id).first()
