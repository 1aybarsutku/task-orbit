from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import Session, declarative_base, sessionmaker

from app.core.config import settings


connect_args = {"check_same_thread": False} if settings.database_url.startswith("sqlite") else {}

engine = create_engine(
    settings.database_url,
    pool_pre_ping=True,
    connect_args=connect_args,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def _ensure_sprint_optional_foreign_keys() -> None:
    inspector = inspect(engine)

    if not inspector.has_table("sprints"):
        return

    columns = {col["name"]: col for col in inspector.get_columns("sprints")}
    board_col = columns.get("board_id")
    project_col = columns.get("project_id")

    # Already compatible.
    if (board_col is None or board_col.get("nullable", True)) and (
        project_col is None or project_col.get("nullable", True)
    ):
        return

    dialect = engine.dialect.name

    with engine.begin() as conn:
        if dialect == "postgresql":
            conn.execute(text("ALTER TABLE sprints ALTER COLUMN board_id DROP NOT NULL"))
            conn.execute(
                text("ALTER TABLE sprints ALTER COLUMN project_id DROP NOT NULL")
            )
            return

        if dialect == "sqlite":
            conn.execute(text("PRAGMA foreign_keys=OFF"))
            conn.execute(
                text(
                    """
                    CREATE TABLE sprints_new (
                        id INTEGER NOT NULL,
                        name VARCHAR NOT NULL,
                        goal TEXT,
                        status VARCHAR NOT NULL,
                        start_date DATE,
                        end_date DATE,
                        planned_start_date DATE,
                        planned_end_date DATE,
                        duration_days INTEGER NOT NULL,
                        board_id INTEGER,
                        project_id INTEGER,
                        tenant_id INTEGER NOT NULL,
                        created_by INTEGER NOT NULL,
                        created_at DATETIME NOT NULL,
                        PRIMARY KEY (id),
                        FOREIGN KEY(board_id) REFERENCES boards (id),
                        FOREIGN KEY(project_id) REFERENCES projects (id),
                        FOREIGN KEY(tenant_id) REFERENCES tenants (id),
                        FOREIGN KEY(created_by) REFERENCES users (id)
                    )
                    """
                )
            )
            conn.execute(
                text(
                    """
                    INSERT INTO sprints_new (
                        id, name, goal, status, start_date, end_date,
                        planned_start_date, planned_end_date, duration_days,
                        board_id, project_id, tenant_id, created_by, created_at
                    )
                    SELECT
                        id, name, goal, status, start_date, end_date,
                        planned_start_date, planned_end_date, duration_days,
                        board_id, project_id, tenant_id, created_by, created_at
                    FROM sprints
                    """
                )
            )
            conn.execute(text("DROP TABLE sprints"))
            conn.execute(text("ALTER TABLE sprints_new RENAME TO sprints"))
            conn.execute(text("CREATE INDEX IF NOT EXISTS ix_sprints_id ON sprints (id)"))
            conn.execute(text("PRAGMA foreign_keys=ON"))


def _ensure_task_optional_foreign_keys() -> None:
    inspector = inspect(engine)

    if not inspector.has_table("tasks"):
        return

    columns = {col["name"]: col for col in inspector.get_columns("tasks")}
    board_col = columns.get("board_id")
    project_col = columns.get("project_id")

    if (board_col is None or board_col.get("nullable", True)) and (
        project_col is None or project_col.get("nullable", True)
    ):
        return

    dialect = engine.dialect.name

    with engine.begin() as conn:
        if dialect == "postgresql":
            conn.execute(text("ALTER TABLE tasks ALTER COLUMN board_id DROP NOT NULL"))
            conn.execute(text("ALTER TABLE tasks ALTER COLUMN project_id DROP NOT NULL"))
            return

        if dialect == "sqlite":
            conn.execute(text("PRAGMA foreign_keys=OFF"))
            conn.execute(
                text(
                    """
                    CREATE TABLE tasks_new (
                        id INTEGER NOT NULL,
                        title VARCHAR NOT NULL,
                        description TEXT,
                        status VARCHAR NOT NULL,
                        priority VARCHAR NOT NULL,
                        labels JSON NOT NULL,
                        due_date DATE,
                        project_id INTEGER,
                        board_id INTEGER,
                        sprint_id INTEGER,
                        team_id INTEGER,
                        tenant_id INTEGER NOT NULL,
                        assigned_to INTEGER,
                        created_by INTEGER NOT NULL,
                        created_at DATETIME NOT NULL,
                        updated_at DATETIME NOT NULL,
                        PRIMARY KEY (id),
                        FOREIGN KEY(project_id) REFERENCES projects (id),
                        FOREIGN KEY(board_id) REFERENCES boards (id),
                        FOREIGN KEY(sprint_id) REFERENCES sprints (id),
                        FOREIGN KEY(team_id) REFERENCES teams (id),
                        FOREIGN KEY(tenant_id) REFERENCES tenants (id),
                        FOREIGN KEY(assigned_to) REFERENCES users (id),
                        FOREIGN KEY(created_by) REFERENCES users (id)
                    )
                    """
                )
            )
            conn.execute(
                text(
                    """
                    INSERT INTO tasks_new (
                        id, title, description, status, priority, labels, due_date,
                        project_id, board_id, sprint_id, team_id, tenant_id, assigned_to,
                        created_by, created_at, updated_at
                    )
                    SELECT
                        id, title, description, status, priority, labels, due_date,
                        project_id, board_id, sprint_id, team_id, tenant_id, assigned_to,
                        created_by, created_at, updated_at
                    FROM tasks
                    """
                )
            )
            conn.execute(text("DROP TABLE tasks"))
            conn.execute(text("ALTER TABLE tasks_new RENAME TO tasks"))
            conn.execute(text("CREATE INDEX IF NOT EXISTS ix_tasks_id ON tasks (id)"))
            conn.execute(text("PRAGMA foreign_keys=ON"))


def ensure_schema_compatibility() -> None:
    _ensure_sprint_optional_foreign_keys()
    _ensure_task_optional_foreign_keys()


def get_db():
    db: Session = SessionLocal()
    try:
        yield db
    finally:
        db.close()
