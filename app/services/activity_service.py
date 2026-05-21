from sqlalchemy.orm import Session

from app.models.activity_log import ActivityLog
from app.repositories import activity_repo


def log_action(
    db: Session,
    *,
    user_id: int,
    tenant_id: int,
    action: str,
    entity_type: str,
    entity_id: int | None = None,
    details: str | None = None,
) -> ActivityLog:
    return activity_repo.create(
        db,
        ActivityLog(
            user_id=user_id,
            tenant_id=tenant_id,
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            details=details,
        ),
    )


def list_activity(db: Session, tenant_id: int, limit: int = 30) -> list[ActivityLog]:
    return activity_repo.list_by_tenant(db, tenant_id, limit=limit)
