from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.comment import Comment
from app.models.user import User
from app.repositories import comment_repo
from app.schemas.comment import CommentCreate
from app.services.activity_service import log_action
from app.services.common import get_task_or_404


def add_comment(db: Session, *, tenant_id: int, actor: User, payload: CommentCreate) -> Comment:
    get_task_or_404(db, tenant_id, payload.task_id)
    comment = comment_repo.create(
        db,
        Comment(
            content=payload.content,
            task_id=payload.task_id,
            tenant_id=tenant_id,
            author_id=actor.id,
        ),
    )
    log_action(
        db,
        user_id=actor.id,
        tenant_id=tenant_id,
        action="COMMENT_ADDED",
        entity_type="comment",
        entity_id=comment.id,
        details=f"Task {payload.task_id}",
    )
    return comment


def list_comments(db: Session, tenant_id: int, task_id: int) -> list[Comment]:
    return comment_repo.list_by_task(db, tenant_id, task_id)


def delete_comment(db: Session, *, tenant_id: int, actor: User, comment_id: int) -> None:
    comment = comment_repo.get_by_id(db, tenant_id, comment_id)
    if not comment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Comment not found")
    if actor.role not in {"owner", "admin", "manager"} and comment.author_id != actor.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You cannot delete this comment")
    log_action(
        db,
        user_id=actor.id,
        tenant_id=tenant_id,
        action="COMMENT_DELETED",
        entity_type="comment",
        entity_id=comment.id,
        details=f"Task {comment.task_id}",
    )
    comment_repo.delete(db, comment)
