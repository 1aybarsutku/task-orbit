from sqlalchemy.orm import Session

from app.models.attachment import Attachment


def create(db: Session, attachment: Attachment) -> Attachment:
    db.add(attachment)
    db.commit()
    db.refresh(attachment)
    return attachment


def list_by_task(db: Session, tenant_id: int, task_id: int) -> list[Attachment]:
    return db.query(Attachment).filter(Attachment.tenant_id == tenant_id, Attachment.task_id == task_id).order_by(Attachment.created_at.desc()).all()


def get_by_id(db: Session, tenant_id: int, attachment_id: int) -> Attachment | None:
    return db.query(Attachment).filter(Attachment.id == attachment_id, Attachment.tenant_id == tenant_id).first()


def delete(db: Session, attachment: Attachment) -> None:
    db.delete(attachment)
    db.commit()
