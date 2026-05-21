from sqlalchemy.orm import Session

from app.models.comment import Comment


def create(db: Session, comment: Comment) -> Comment:
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return comment


def list_by_task(db: Session, tenant_id: int, task_id: int) -> list[Comment]:
    return db.query(Comment).filter(Comment.tenant_id == tenant_id, Comment.task_id == task_id).order_by(Comment.created_at.asc()).all()


def get_by_id(db: Session, tenant_id: int, comment_id: int) -> Comment | None:
    return db.query(Comment).filter(Comment.id == comment_id, Comment.tenant_id == tenant_id).first()


def delete(db: Session, comment: Comment) -> None:
    db.delete(comment)
    db.commit()
