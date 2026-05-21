from collections import Counter
from datetime import date, timedelta

from sqlalchemy.orm import Session

from app.models.activity_log import ActivityLog
from app.models.sprint import Sprint
from app.models.task import Task


def get_dashboard_overview(db: Session, tenant_id: int) -> dict:
    tasks = db.query(Task).filter(Task.tenant_id == tenant_id).all()
    sprints = db.query(Sprint).filter(Sprint.tenant_id == tenant_id).all()
    activity_logs = db.query(ActivityLog).filter(ActivityLog.tenant_id == tenant_id).all()

    today = date.today()
    total_tasks = len(tasks)
    active_tasks = sum(1 for task in tasks if task.status != "Done")
    overdue_tasks = sum(1 for task in tasks if task.due_date and task.due_date < today and task.status != "Done")
    active_sprints = [sprint for sprint in sprints if sprint.status == "active"]
    sprint_progress = 0

    if active_sprints:
        sprint_tasks = [task for task in tasks if task.sprint_id == active_sprints[0].id]
        if sprint_tasks:
            sprint_progress = round(sum(1 for task in sprint_tasks if task.status == "Done") / len(sprint_tasks) * 100)

    status_counter = Counter(task.status for task in tasks)
    daily_counter = Counter(log.timestamp.date().isoformat() for log in activity_logs)

    weekly_activity = []
    for offset in range(6, -1, -1):
        current_day = today - timedelta(days=offset)
        weekly_activity.append({"date": current_day.isoformat(), "count": daily_counter.get(current_day.isoformat(), 0)})

    return {
        "metrics": {
            "total_tasks": total_tasks,
            "active_tasks": active_tasks,
            "overdue_tasks": overdue_tasks,
            "sprint_progress": sprint_progress,
        },
        "status_breakdown": [{"label": label, "value": value} for label, value in status_counter.items()],
        "weekly_activity": weekly_activity,
    }
