from sqlalchemy.orm import Session

from app.models.activity_log import ActivityLog


def create(db: Session, activity: ActivityLog) -> ActivityLog:
    db.add(activity)
    db.commit()
    db.refresh(activity)
    return activity


def list_by_tenant(db: Session, tenant_id: int, limit: int = 50) -> list[ActivityLog]:
    return (
        db.query(ActivityLog)
        .filter(ActivityLog.tenant_id == tenant_id)
        .order_by(ActivityLog.timestamp.desc())
        .limit(limit)
        .all()
    )
