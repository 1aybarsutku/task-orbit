import os
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, UploadFile
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_tenant, require_role
from app.models.report import Report, ReportAttachment
from app.models.user import User
from app.schemas.report import ReportOut


router = APIRouter(prefix="/reports", tags=["Reports"])

UPLOAD_DIR = Path("uploads/reports")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


@router.get("/", response_model=list[ReportOut])
def list_reports(
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant),
):
    return (
        db.query(Report)
        .filter(Report.tenant_id == tenant_id)
        .order_by(Report.created_at.desc())
        .all()
    )


@router.post("/", response_model=ReportOut)
async def create_report(
    title: str = Form(...),
    content: str = Form(""),
    from_user_id: int = Form(...),
    to_user_id: int = Form(...),
    project_id: int | None = Form(None),
    sprint_id: int | None = Form(None),
    task_id: int | None = Form(None),
    files: list[UploadFile] = File(default=[]),
    db: Session = Depends(get_db),
    actor: User = Depends(require_role(["owner", "admin", "manager", "member"])),
):
    report = Report(
        title=title,
        content=content,
        from_user_id=from_user_id,
        to_user_id=to_user_id,
        project_id=project_id,
        sprint_id=sprint_id,
        task_id=task_id,
        tenant_id=actor.tenant_id,
        created_by=actor.id,
    )

    db.add(report)
    db.commit()
    db.refresh(report)

    for file in files:
        if not file.filename:
            continue

        safe_name = file.filename.replace("/", "_").replace("\\", "_")
        file_path = UPLOAD_DIR / f"report_{report.id}_{safe_name}"

        content_bytes = await file.read()

        with open(file_path, "wb") as output:
            output.write(content_bytes)

        attachment = ReportAttachment(
            report_id=report.id,
            file_name=safe_name,
            file_path=str(file_path),
            file_size=len(content_bytes),
        )

        db.add(attachment)

    db.commit()
    db.refresh(report)

    return report