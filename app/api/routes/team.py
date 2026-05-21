from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_tenant, require_role
from app.models.team import Team
from app.models.user import User
from app.schemas.team import TeamCreate, TeamOut, TeamUpdate


router = APIRouter(prefix="/teams", tags=["Teams"])


@router.get("/", response_model=list[TeamOut])
def list_teams(
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant),
):
    return (
        db.query(Team)
        .filter(Team.tenant_id == tenant_id)
        .order_by(Team.created_at.desc())
        .all()
    )


@router.get("/{team_id}", response_model=TeamOut)
def get_team(
    team_id: int,
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant),
):
    team = (
        db.query(Team)
        .filter(Team.id == team_id, Team.tenant_id == tenant_id)
        .first()
    )

    if not team:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Team not found")

    return team


@router.post("/", response_model=TeamOut)
def create_team(
    payload: TeamCreate,
    db: Session = Depends(get_db),
    actor: User = Depends(require_role(["owner", "admin", "manager"])),
):
    team = Team(
        name=payload.name,
        description=payload.description,
        tenant_id=actor.tenant_id,
        created_by=actor.id,
    )

    db.add(team)
    db.commit()
    db.refresh(team)
    return team


@router.put("/{team_id}", response_model=TeamOut)
def update_team(
    team_id: int,
    payload: TeamUpdate,
    db: Session = Depends(get_db),
    actor: User = Depends(require_role(["owner", "admin", "manager"])),
):
    team = (
        db.query(Team)
        .filter(Team.id == team_id, Team.tenant_id == actor.tenant_id)
        .first()
    )

    if not team:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Team not found")

    update_data = payload.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(team, field, value)

    db.add(team)
    db.commit()
    db.refresh(team)
    return team


@router.delete("/{team_id}")
def delete_team(
    team_id: int,
    db: Session = Depends(get_db),
    actor: User = Depends(require_role(["owner", "admin"])),
):
    team = (
        db.query(Team)
        .filter(Team.id == team_id, Team.tenant_id == actor.tenant_id)
        .first()
    )

    if not team:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Team not found")

    db.delete(team)
    db.commit()
    return {"message": "Team deleted"}