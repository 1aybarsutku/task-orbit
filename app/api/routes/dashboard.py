from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_tenant
from app.services.dashboard_service import get_dashboard_overview


router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/overview")
def overview(
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant),
):
    return get_dashboard_overview(db, tenant_id)
