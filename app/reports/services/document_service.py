# Печатная форма «Справка».
from datetime import datetime, timezone

from io import BytesIO
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.models.task import Task
from app.reports.generators.pdf_generator import PDFGenerator


def generate_tasks_summary(db: Session, user, date_from, date_to) -> BytesIO:
    """Справка по задачам за период: шапка (владелец, период), таблица
    задач, ИТОГО плановых и фактических минут (аналог счёта слайда 13)."""
    tasks = (
        db.query(Task)
        .filter(
            Task.owner_id == user.id,
            Task.created_at >= date_from,
            Task.created_at <= f"{date_to} 23:59:59",
        )
        .order_by(Task.created_at)
        .all()
    )
    if not tasks:
        raise NotFoundError("Tasks for period", f"{date_from}..{date_to}")

    context = {
        "owner": {
            "first_name": user.first_name,
            "last_name": user.last_name,
            "login": user.login,          # адрес электронной почты (ФТ 1 работы №1)
        },
        "period": {"from": str(date_from), "to": str(date_to)},
        "generated_at": datetime.now(timezone.utc).strftime("%d.%m.%Y"),
        "tasks": [
            {
                "category": t.category.name if t.category else "—",
                "title": t.title,
                "priority": t.priority.value,
                "due_date": t.due_date.strftime("%d.%m.%Y") if t.due_date else "—",
                "estimated": t.estimated_minutes or 0,
                "actual": t.actual_minutes or 0,
                "status": "Выполнена" if t.is_completed else "Активна",
            }
            for t in tasks
        ],
        "total_estimated": sum(t.estimated_minutes or 0 for t in tasks),
        "total_actual": sum(t.actual_minutes or 0 for t in tasks),
    }
    return PDFGenerator().generate_from_template("report.html", context)
