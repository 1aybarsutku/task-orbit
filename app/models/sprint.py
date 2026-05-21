from datetime import datetime

from sqlalchemy import Column, Date, DateTime, ForeignKey, Integer, String, Text

from app.core.database import Base


class Sprint(Base):
    __tablename__ = "sprints"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String, nullable=False)
    goal = Column(Text, nullable=True)
    status = Column(String, default="planned", nullable=False)

    start_date = Column(Date, nullable=True)
    end_date = Column(Date, nullable=True)

    planned_start_date = Column(Date, nullable=True)
    planned_end_date = Column(Date, nullable=True)

    duration_days = Column(Integer, nullable=False, default=14)

    board_id = Column(Integer, ForeignKey("boards.id"), nullable=True)
    project_id = Column(Integer, ForeignKey("projects.id"), nullable=True)

    tenant_id = Column(Integer, ForeignKey("tenants.id"), nullable=False)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)