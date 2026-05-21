from sqlalchemy.orm import Session

from app.models.board import Board
from app.models.user import User
from app.repositories import board_repo
from app.schemas.board import BoardCreate, BoardUpdate
from app.services.activity_service import log_action
from app.services.common import get_board_or_404, get_project_or_404


def create_board(db: Session, *, tenant_id: int, actor: User, payload: BoardCreate) -> Board:
    get_project_or_404(db, tenant_id, payload.project_id)
    board = board_repo.create(
        db,
        Board(
            name=payload.name,
            description=payload.description,
            project_id=payload.project_id,
            tenant_id=tenant_id,
            created_by=actor.id,
        ),
    )
    log_action(
        db,
        user_id=actor.id,
        tenant_id=tenant_id,
        action="BOARD_CREATED",
        entity_type="board",
        entity_id=board.id,
        details=board.name,
    )
    return board


def list_boards(db: Session, tenant_id: int) -> list[Board]:
    return board_repo.list_by_tenant(db, tenant_id)


def get_board(db: Session, tenant_id: int, board_id: int) -> Board:
    return get_board_or_404(db, tenant_id, board_id)


def update_board(db: Session, *, tenant_id: int, actor: User, board_id: int, payload: BoardUpdate) -> Board:
    board = get_board_or_404(db, tenant_id, board_id)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(board, field, value)
    db.commit()
    db.refresh(board)
    log_action(
        db,
        user_id=actor.id,
        tenant_id=tenant_id,
        action="BOARD_UPDATED",
        entity_type="board",
        entity_id=board.id,
        details=board.name,
    )
    return board


def delete_board(db: Session, *, tenant_id: int, actor: User, board_id: int) -> None:
    board = get_board_or_404(db, tenant_id, board_id)
    log_action(
        db,
        user_id=actor.id,
        tenant_id=tenant_id,
        action="BOARD_DELETED",
        entity_type="board",
        entity_id=board.id,
        details=board.name,
    )
    board_repo.delete(db, board)
