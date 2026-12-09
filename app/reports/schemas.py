from pydantic import BaseModel


class DashboardKPI(BaseModel):
    """KPI-сводка дашборда за период (задание 2.1)."""

    period: str
    created_tasks: int
    completed_tasks: int
    completion_rate: float          # доля выполненных, 0..1
    planned_minutes: int            # SUM(estimated_minutes) за период
    actual_minutes: int             # SUM(actual_minutes) за период


class ChartPoint(BaseModel):
    """Точка ряда графика: по дням либо по месяцам."""

    date: str                       # YYYY-MM-DD (week\month) либо YYYY-MM (year)
    completed: int


class CategoryPerformanceRow(BaseModel):
    """Строка аналитики по категориям за период (задание 3)."""

    name: str | None                # имя категории (None — без категории)
    tasks: int
    completed: int
    actual_minutes: int
    avg_actual_minutes: float | None
    completion_rate: float
