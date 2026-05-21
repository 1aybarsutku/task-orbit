from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_tenant, require_role
from app.models.user import User
from app.schemas.comment import CommentCreate, CommentOut
from app.services.comment_service import add_comment, delete_comment, list_comments


router = APIRouter(prefix="/comments", tags=["Comments"])


@router.get("/", response_model=list[CommentOut])
def list_all(
    task_id: int = Query(...),
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant),
):
    return list_comments(db, tenant_id, task_id)


@router.post("/", response_model=CommentOut)
def create(
    payload: CommentCreate,
    db: Session = Depends(get_db),
    actor: User = Depends(require_role(["owner", "admin", "manager", "member"])),
):
    return add_comment(db, tenant_id=actor.tenant_id, actor=actor, payload=payload)


@router.delete("/{comment_id}")
def delete(
    comment_id: int,
    db: Session = Depends(get_db),
    actor: User = Depends(require_role(["owner", "admin", "manager", "member"])),
):
    delete_comment(db, tenant_id=actor.tenant_id, actor=actor, comment_id=comment_id)
    return {"message": "Comment deleted"}
