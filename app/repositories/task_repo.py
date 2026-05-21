from sqlalchemy.orm import Session

from app.models.task import Task


def create(db: Session, task: Task) -> Task:
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


def list_by_tenant(db: Session, tenant_id: int, board_id: int | None = None) -> list[Task]:
    query = db.query(Task).filter(Task.tenant_id == tenant_id)
    if board_id is not None:
        query = query.filter(Task.board_id == board_id)
    return query.order_by(Task.updated_at.desc()).all()


def get_by_id(db: Session, tenant_id: int, task_id: int) -> Task | None:
    return db.query(Task).filter(Task.id == task_id, Task.tenant_id == tenant_id).first()


def delete(db: Session, task: Task) -> None:
    db.delete(task)
    db.commit()
