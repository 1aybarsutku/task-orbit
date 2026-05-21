from datetime import date

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.project import Project
from app.models.task import Task
from app.models.sprint import Sprint


def _is_sprint_overdue(sprint: Sprint) -> bool:
    return (
        sprint.end_date is not None
        and sprint.status != "completed"
        and date.today() > sprint.end_date
    )


def _sync_sprint_status(db: Session, sprint_id: int, tenant_id: int) -> None:
    sprint = (
        db.query(Sprint)
        .filter(Sprint.id == sprint_id, Sprint.tenant_id == tenant_id)
        .first()
    )

    if not sprint:
        return

    sprint_tasks = (
        db.query(Task)
        .filter(Task.sprint_id == sprint_id, Task.tenant_id == tenant_id)
        .all()
    )

    if sprint_tasks and all(task.status == "done" for task in sprint_tasks):
        sprint.status = "completed"
    elif _is_sprint_overdue(sprint):
        sprint.status = "overdue"
    elif sprint_tasks:
        sprint.status = "active"
    else:
        sprint.status = "planned"

    db.add(sprint)
    db.commit()
    db.refresh(sprint)


def list_tasks(
    db: Session,
    tenant_id: int,
    board_id: int | None = None,
    project_id: int | None = None,
    sprint_id: int | None = None,
    team_id: int | None = None,
    status: str | None = None,
):
    query = db.query(Task).filter(Task.tenant_id == tenant_id)

    if board_id is not None:
        query = query.filter(Task.board_id == board_id)

    if project_id is not None:
        query = query.filter(Task.project_id == project_id)

    if sprint_id is not None:
        query = query.filter(Task.sprint_id == sprint_id)

    if team_id is not None:
        query = query.filter(Task.team_id == team_id)

    if status is not None:
        query = query.filter(Task.status == status)

    return query.order_by(Task.created_at.desc()).all()


def get_task(db: Session, tenant_id: int, task_id: int):
    task = (
        db.query(Task)
        .filter(Task.id == task_id, Task.tenant_id == tenant_id)
        .first()
    )

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    return task


def create_task(db: Session, tenant_id: int, actor, payload):
    if payload.project_id is not None:
        project = (
            db.query(Project)
            .filter(Project.id == payload.project_id, Project.tenant_id == tenant_id)
            .first()
        )
        if not project:
            raise HTTPException(status_code=404, detail="Project not found")

    if payload.sprint_id is not None:
        sprint = (
            db.query(Sprint)
            .filter(Sprint.id == payload.sprint_id, Sprint.tenant_id == tenant_id)
            .first()
        )
        if not sprint:
            raise HTTPException(status_code=404, detail="Sprint not found")

        # If sprint is project-bound, task project must match that project.
        if sprint.project_id is not None:
            if payload.project_id is None:
                payload.project_id = sprint.project_id
            elif payload.project_id != sprint.project_id:
                raise HTTPException(
                    status_code=422,
                    detail="Selected sprint belongs to a different project",
                )

    if payload.project_id is None and payload.sprint_id is None:
        raise HTTPException(
            status_code=422,
            detail="Either project_id or sprint_id must be provided",
        )

    task = Task(
        title=payload.title,
        description=payload.description,
        priority=payload.priority,
        labels=payload.labels,
        due_date=payload.due_date,
        project_id=payload.project_id,
        board_id=None,
        sprint_id=payload.sprint_id,
        team_id=payload.team_id,
        assigned_to=payload.assigned_to,
        status=payload.status or "backlog",
        tenant_id=tenant_id,
        created_by=actor.id,
    )

    db.add(task)
    db.commit()
    db.refresh(task)

    if task.sprint_id:
        _sync_sprint_status(db, sprint_id=task.sprint_id, tenant_id=tenant_id)

    return task


def update_task(db: Session, tenant_id: int, actor, task_id: int, payload):
    task = (
        db.query(Task)
        .filter(Task.id == task_id, Task.tenant_id == tenant_id)
        .first()
    )

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    old_sprint_id = task.sprint_id

    update_data = payload.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(task, field, value)

    db.add(task)
    db.commit()
    db.refresh(task)

    if old_sprint_id:
        _sync_sprint_status(db, sprint_id=old_sprint_id, tenant_id=tenant_id)

    if task.sprint_id and task.sprint_id != old_sprint_id:
        _sync_sprint_status(db, sprint_id=task.sprint_id, tenant_id=tenant_id)

    return task


def delete_task(db: Session, tenant_id: int, actor, task_id: int):
    task = (
        db.query(Task)
        .filter(Task.id == task_id, Task.tenant_id == tenant_id)
        .first()
    )

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    sprint_id = task.sprint_id

    db.delete(task)
    db.commit()

    if sprint_id:
        _sync_sprint_status(db, sprint_id=sprint_id, tenant_id=tenant_id)


def assign_task(db: Session, tenant_id: int, actor, task_id: int, payload):
    task = (
        db.query(Task)
        .filter(Task.id == task_id, Task.tenant_id == tenant_id)
        .first()
    )

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    task.assigned_to = payload.user_id
    db.add(task)
    db.commit()
    db.refresh(task)

    return task


def update_task_status(db: Session, tenant_id: int, actor, task_id: int, payload):
    task = (
        db.query(Task)
        .filter(Task.id == task_id, Task.tenant_id == tenant_id)
        .first()
    )

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    task.status = payload.status
    db.add(task)
    db.commit()
    db.refresh(task)

    if task.sprint_id:
        _sync_sprint_status(db, sprint_id=task.sprint_id, tenant_id=tenant_id)

    return task
