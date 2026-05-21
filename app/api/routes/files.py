from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, UploadFile
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_tenant, require_role
from app.models.file_item import FileItem
from app.models.user import User
from app.schemas.file_item import FileItemOut


router = APIRouter(prefix="/files", tags=["Files"])

UPLOAD_DIR = Path("uploads/files")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


@router.get("/", response_model=list[FileItemOut])
def list_files(
    db: Session = Depends(get_db),
    tenant_id: int = Depends(get_current_tenant),
):
    return (
        db.query(FileItem)
        .filter(FileItem.tenant_id == tenant_id)
        .order_by(FileItem.created_at.desc())
        .all()
    )


@router.post("/", response_model=list[FileItemOut])
async def upload_files(
    note: str = Form(""),
    to_user_id: int | None = Form(None),
    project_id: int | None = Form(None),
    sprint_id: int | None = Form(None),
    task_id: int | None = Form(None),
    files: list[UploadFile] = File(...),
    db: Session = Depends(get_db),
    actor: User = Depends(require_role(["owner", "admin", "manager", "member"])),
):
    saved_files = []

    for file in files:
        if not file.filename:
            continue

        safe_name = file.filename.replace("/", "_").replace("\\", "_")
        file_path = UPLOAD_DIR / f"user_{actor.id}_{safe_name}"

        content = await file.read()

        with open(file_path, "wb") as output:
            output.write(content)

        item = FileItem(
            file_name=safe_name,
            file_path=str(file_path),
            file_size=len(content),
            note=note,
            from_user_id=actor.id,
            to_user_id=to_user_id,
            project_id=project_id,
            sprint_id=sprint_id,
            task_id=task_id,
            tenant_id=actor.tenant_id,
            created_by=actor.id,
        )

        db.add(item)
        saved_files.append(item)

    db.commit()

    for item in saved_files:
        db.refresh(item)

    return saved_files