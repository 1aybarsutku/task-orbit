from sqlalchemy.orm import Session

from app.models.board import Board


def create(db: Session, board: Board) -> Board:
    db.add(board)
    db.commit()
    db.refresh(board)
    return board


def list_by_tenant(db: Session, tenant_id: int) -> list[Board]:
    return db.query(Board).filter(Board.tenant_id == tenant_id).order_by(Board.created_at.desc()).all()


def get_by_id(db: Session, tenant_id: int, board_id: int) -> Board | None:
    return db.query(Board).filter(Board.id == board_id, Board.tenant_id == tenant_id).first()


def delete(db: Session, board: Board) -> None:
    db.delete(board)
    db.commit()
