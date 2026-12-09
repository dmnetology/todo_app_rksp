from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.task import Task
from app.models.category import Category


def get_category_performance(db: Session, user, date_from, date_to) -> list[dict]:
    """Аналитический GROUP BY по категориям за период (слайд 8, домен задач):

    SELECT category, COUNT(*), COUNT(выполненных), SUM(actual), AVG(actual)
    FROM tasks LEFT JOIN categories
    WHERE owner_id = ... AND created_at BETWEEN date_from AND date_to
    GROUP BY name ORDER BY COUNT(*) DESC.
    """
    rows = (
        db.query(
            Category.name.label("name"),
            func.count(Task.id).label("tasks"),
            # COUNT(completed_at) — только ненулевые: дата ставится при выполнении.
            func.count(Task.completed_at).label("completed"),
            func.coalesce(func.sum(Task.actual_minutes), 0).label("actual"),
            func.avg(Task.actual_minutes).label("avg_actual"),
        )
        .join(Category, Task.category_id == Category.id, isouter=True)
        .filter(
            Task.owner_id == user.id,
            Task.created_at.between(date_from, date_with_end(date_to)),
        )
        .group_by(Category.name)
        .order_by(func.count(Task.id).desc())
        .all()
    )
    return [
        {
            "name": r.name,
            "tasks": r.tasks,
            "completed": r.completed,
            "actual_minutes": r.actual,
            "avg_actual_minutes": r.avg_actual,
            "completion_rate": round(r.completed / r.tasks, 4) if r.tasks else 0.0,
        }
        for r in rows
    ]


def date_with_end(date_to):
    """Правая граница периода включительно (конец дня date_to)."""
    return f"{date_to} 23:59:59"
