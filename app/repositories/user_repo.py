from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.user import User


def get_by_id(db: Session, tenant_id: int, user_id: int) -> User | None:
    return db.query(User).filter(User.id == user_id, User.tenant_id == tenant_id).first()


def get_by_email(db: Session, email: str) -> User | None:
    normalized_email = email.strip().lower()
    return db.query(User).filter(func.lower(User.email) == normalized_email).first()


def get_by_full_name(db: Session, full_name: str) -> User | None:
    normalized_name = full_name.strip().lower()
    return db.query(User).filter(func.lower(func.trim(User.full_name)) == normalized_name).first()


def list_by_tenant(db: Session, tenant_id: int) -> list[User]:
    return db.query(User).filter(User.tenant_id == tenant_id).order_by(User.created_at.desc()).all()


def create(db: Session, user: User) -> User:
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def delete(db: Session, user: User) -> None:
    db.delete(user)
    db.commit()
