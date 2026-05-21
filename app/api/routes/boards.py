from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_tenant, require_role
from app.models.user import User
from app.schemas.board import BoardCreate, BoardOut, BoardUpdate
from app.services.board_service import create_board, delete_board, get_board, list_boards, update_board


router = APIRouter(prefix="/boards", tags=["Boards"])


@router.get("/", response_model=list[BoardOut])
def list_all(
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant),
):
    return list_boards(db, tenant_id)


@router.get("/{board_id}", response_model=BoardOut)
def get_one(
    board_id: int,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant),
):
    return get_board(db, tenant_id, board_id)


@router.post("/", response_model=BoardOut)
def create(
    payload: BoardCreate,
    db: Session = Depends(get_db),
    actor: User = Depends(require_role(["owner", "admin", "manager"])),
):
    return create_board(db, tenant_id=actor.tenant_id, actor=actor, payload=payload)


@router.put("/{board_id}", response_model=BoardOut)
def update(
    board_id: int,
    payload: BoardUpdate,
    db: Session = Depends(get_db),
    actor: User = Depends(require_role(["owner", "admin", "manager"])),
):
    return update_board(db, tenant_id=actor.tenant_id, actor=actor, board_id=board_id, payload=payload)


@router.delete("/{board_id}")
def delete(
    board_id: int,
    db: Session = Depends(get_db),
    actor: User = Depends(require_role(["owner", "admin", "manager"])),
):
    delete_board(db, tenant_id=actor.tenant_id, actor=actor, board_id=board_id)
    return {"message": "Board deleted"}
