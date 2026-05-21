from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.board import Board
from app.models.project import Project
from app.models.sprint import Sprint
from app.models.task import Task
from app.models.user import User
from app.repositories import board_repo, project_repo, sprint_repo, task_repo, user_repo


ALLOWED_ROLES = {"owner", "admin", "manager", "member", "viewer"}
TASK_STATUSES = {"Backlog", "Todo", "In Progress", "Review", "Done"}
TASK_PRIORITIES = {"low", "medium", "high", "urgent"}


def ensure_role(role: str) -> str:
    if role not in ALLOWED_ROLES:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Invalid role")
    return role


def ensure_task_status(status_value: str) -> str:
    if status_value not in TASK_STATUSES:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Invalid task status")
    return status_value


def ensure_priority(priority: str) -> str:
    if priority not in TASK_PRIORITIES:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Invalid task priority")
    return priority


def get_user_or_404(db: Session, tenant_id: int, user_id: int) -> User:
    user = user_repo.get_by_id(db, tenant_id, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user


def get_project_or_404(db: Session, tenant_id: int, project_id: int) -> Project:
    project = project_repo.get_by_id(db, tenant_id, project_id)
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found")
    return project


def get_board_or_404(db: Session, tenant_id: int, board_id: int) -> Board:
    board = board_repo.get_by_id(db, tenant_id, board_id)
    if not board:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Board not found")
    return board


def get_sprint_or_404(db: Session, tenant_id: int, sprint_id: int | None) -> Sprint | None:
    if sprint_id is None:
        return None
    sprint = sprint_repo.get_by_id(db, tenant_id, sprint_id)
    if not sprint:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Sprint not found")
    return sprint


def get_task_or_404(db: Session, tenant_id: int, task_id: int) -> Task:
    task = task_repo.get_by_id(db, tenant_id, task_id)
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return task
