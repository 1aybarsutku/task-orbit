from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.attachment import Attachment
from app.models.user import User
from app.repositories import attachment_repo
from app.schemas.attachment import AttachmentCreate
from app.services.activity_service import log_action
from app.services.common import get_task_or_404


def create_attachment(db: Session, *, tenant_id: int, actor: User, payload: AttachmentCreate) -> Attachment:
    get_task_or_404(db, tenant_id, payload.task_id)
    attachment = attachment_repo.create(
        db,
        Attachment(
            file_name=payload.file_name,
            file_url=payload.file_url,
            file_size=payload.file_size,
            task_id=payload.task_id,
            tenant_id=tenant_id,
            uploader_id=actor.id,
        ),
    )
    log_action(
        db,
        user_id=actor.id,
        tenant_id=tenant_id,
        action="ATTACHMENT_UPLOADED",
        entity_type="attachment",
        entity_id=attachment.id,
        details=payload.file_name,
    )
    return attachment


def list_attachments(db: Session, tenant_id: int, task_id: int) -> list[Attachment]:
    return attachment_repo.list_by_task(db, tenant_id, task_id)


def delete_attachment(db: Session, *, tenant_id: int, actor: User, attachment_id: int) -> None:
    attachment = attachment_repo.get_by_id(db, tenant_id, attachment_id)
    if not attachment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Attachment not found")
    if actor.role not in {"owner", "admin", "manager"} and attachment.uploader_id != actor.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You cannot delete this attachment")
    log_action(
        db,
        user_id=actor.id,
        tenant_id=tenant_id,
        action="ATTACHMENT_DELETED",
        entity_type="attachment",
        entity_id=attachment.id,
        details=attachment.file_name,
    )
    attachment_repo.delete(db, attachment)
