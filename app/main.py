from fastapi import APIRouter, FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import (
    attachments,
    auth,
    boards,
    comments,
    dashboard,
    files,
    notification,
    project,
    reports,
    sprints,
    task,
    team,
    tenants,
    users,
)
from app.core.config import settings
from app.core.database import Base, engine, ensure_schema_compatibility
from app.models import (
    activity_log,
    attachment,
    board,
    comment,
    notification as notification_model,
    file_item as file_item_model,
    project as project_model,
    report as report_model,
    sprint as sprint_model,
    task as task_model,
    team as team_model,
    tenant,
    user,
)

app = FastAPI(title=settings.app_name)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

api_router = APIRouter(prefix="/api")

api_router.include_router(auth.router)
api_router.include_router(tenants.router)
api_router.include_router(users.router)
api_router.include_router(project.router)
api_router.include_router(boards.router)
api_router.include_router(task.router)
api_router.include_router(sprints.router)
api_router.include_router(team.router)
api_router.include_router(comments.router)
api_router.include_router(attachments.router)
api_router.include_router(notification.router)
api_router.include_router(dashboard.router)
api_router.include_router(files.router)
api_router.include_router(reports.router)
app.include_router(api_router)


@app.get("/")
def root():
    return {"name": settings.app_name, "status": "ok"}


@app.get("/health")
def health():
    with engine.connect():
        return {"status": "healthy"}


@app.on_event("startup")
def create_tables():
    Base.metadata.create_all(bind=engine)
    ensure_schema_compatibility()
