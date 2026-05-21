from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_tenant, require_role
from app.models.user import User
from app.schemas.attachment import AttachmentCreate, AttachmentOut
from app.services.attachment_service import create_attachment, delete_attachment, list_attachments


router = APIRouter(prefix="/attachments", tags=["Attachments"])


@router.get("/", response_model=list[AttachmentOut])
def list_all(
    task_id: int = Query(...),
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant),
):
    return list_attachments(db, tenant_id, task_id)


@router.post("/", response_model=AttachmentOut)
def upload(
    payload: AttachmentCreate,
    db: Session = Depends(get_db),
    actor: User = Depends(require_role(["owner", "admin", "manager", "member"])),
):
    return create_attachment(db, tenant_id=actor.tenant_id, actor=actor, payload=payload)


@router.delete("/{attachment_id}")
def delete(
    attachment_id: int,
    db: Session = Depends(get_db),
    actor: User = Depends(require_role(["owner", "admin", "manager", "member"])),
):
    delete_attachment(db, tenant_id=actor.tenant_id, actor=actor, attachment_id=attachment_id)
    return {"message": "Attachment deleted"}
