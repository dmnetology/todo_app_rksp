from datetime import datetime, timedelta

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.task import Task
from app.models.category import Category

PERIOD_DAYS = {"day": 1, "week": 7, "month": 30, "year": 365}


def get_kpi_summary(db: Session, user, period: str) -> dict:
    """Сводка KPI за период — данные владельца (как во всём API)."""
    date_from = datetime.utcnow() - timedelta(days=PERIOD_DAYS[period])

    total = db.query(func.count(Task.id)).filter(
        Task.owner_id == user.id, Task.created_at >= date_from
    ).scalar()
    completed = db.query(func.count(Task.id)).filter(
        Task.owner_id == user.id, Task.is_completed.is_(True),
        Task.completed_at >= date_from,
    ).scalar()
    agg = db.query(
        func.coalesce(func.sum(Task.estimated_minutes), 0).label("planned"),
        func.coalesce(func.sum(Task.actual_minutes), 0).label("actual"),
    ).filter(
        Task.owner_id == user.id, Task.created_at >= date_from
    ).first()

    return {
        "period": period,
        "created_tasks": total,
        "completed_tasks": completed,
        # Доля выполненных — смысл статистики работы №6.
        "completion_rate": round(completed / total, 4) if total else 0.0,
        "planned_minutes": agg.planned,
        "actual_minutes": agg.actual,
    }


def get_completion_chart(db: Session, user, period: str) -> list[dict]:
    """Ряд выполненных задач: по дням (week\month) либо по месяцам (year).

    Развитие отчёта by-month работы №6: период + гранулярность.
    Группировка даты — PostgreSQL date_trunc; для тестов на SQLite —
    ветвление диалекта с strftime (как в работе №6).
    """
    date_from = datetime.utcnow() - timedelta(days=PERIOD_DAYS[period])
    bucket_fmt = "%Y-%m" if period == "year" else "%Y-%m-%d"
    filters = (
        Task.owner_id == user.id,
        Task.is_completed.is_(True),
        Task.completed_at >= date_from,
    )

    if db.bind.dialect.name == "sqlite":
        bucket = func.strftime(bucket_fmt, Task.completed_at).label("bucket")
        rows = (
            db.query(bucket, func.count(Task.id).label("completed"))
            .filter(*filters)
            .group_by(bucket)
            .order_by(bucket)
            .all()
        )
        return [{"date": r.bucket, "completed": r.completed} for r in rows]

    trunc = func.date_trunc("month" if period == "year" else "day", Task.completed_at)
    bucket = trunc.label("bucket")
    rows = (
        db.query(bucket, func.count(Task.id).label("completed"))
        .filter(*filters)
        .group_by(bucket)
        .order_by(bucket)
        .all()
    )
    return [{"date": r.bucket.strftime(bucket_fmt), "completed": r.completed} for r in rows]


def get_top_categories(db: Session, user, limit: int = 5) -> list[dict]:
    """Топ категорий — переезд отчёта top-categories работы №6."""
    rows = (
        db.query(
            Category.name.label("name"),
            func.count(Task.id).label("tasks"),
            func.coalesce(func.sum(Task.actual_minutes), 0).label("minutes"),
        )
        .join(Task, Task.category_id == Category.id)
        .filter(Task.owner_id == user.id)
        .group_by(Category.name)
        .order_by(func.count(Task.id).desc())
        .limit(limit)
        .all()
    )
    return [{"name": r.name, "tasks": r.tasks, "minutes": r.minutes} for r in rows]
