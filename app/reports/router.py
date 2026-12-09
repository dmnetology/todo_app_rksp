from datetime import date

from fastapi import APIRouter, Depends, Query, Response
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.database import get_db
from app.models.user import User
from app.reports.schemas import CategoryPerformanceRow, ChartPoint, DashboardKPI
from app.reports.services.analytics_service import get_category_performance
from app.reports.services.dashboard_service import (
    get_completion_chart,
    get_kpi_summary,
    get_top_categories,
)
from app.reports.services.document_service import generate_tasks_summary
from app.reports.generators.csv_generator import generate_csv
from app.reports.generators.excel_generator import generate_excel

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("/dashboard/kpi", response_model=DashboardKPI)
def kpi(
    period: str = Query(default="month", pattern="^(day|week|month|year)$"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """KPI-сводка дашборда за период (задание 2.1)."""
    return get_kpi_summary(db=db, user=current_user, period=period)


@router.get("/dashboard/completion-chart", response_model=list[ChartPoint])
def completion_chart(
    period: str = Query(default="month", pattern="^(week|month|year)$"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Ряд выполненных задач для линейного графика (задание 2.2)."""
    return get_completion_chart(db=db, user=current_user, period=period)


@router.get("/dashboard/top-categories")
def top_categories(
    limit: int = Query(default=5, ge=1, le=20),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Топ категорий — потребление в работе №12 (задание 2.3)."""
    return get_top_categories(db=db, user=current_user, limit=limit)


@router.get("/analytics/category-performance", response_model=list[CategoryPerformanceRow])
def category_performance(
    date_from: date,
    date_to: date,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Аналитика по категориям за период (задание 3)."""
    return get_category_performance(db=db, user=current_user, date_from=date_from, date_to=date_to)


@router.get("/analytics/category-performance/csv")
def export_csv(
    date_from: date,
    date_to: date,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Экспорт аналитики в CSV (BOM — кириллица открывается в Excel)."""
    headers = ["name", "tasks", "completed", "actual_minutes", "avg_actual_minutes", "completion_rate"]
    rows = get_category_performance(db=db, user=current_user, date_from=date_from, date_to=date_to)
    content = generate_csv(rows, headers)
    return Response(
        content=content,
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=category_performance.csv"},
    )


@router.get("/analytics/category-performance/excel")
def export_excel(
    date_from: date,
    date_to: date,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Экспорт аналитики в Excel с форматированием (слайд 11)."""
    headers = ["name", "tasks", "completed", "actual_minutes", "avg_actual_minutes", "completion_rate"]
    rows = get_category_performance(db=db, user=current_user, date_from=date_from, date_to=date_to)
    workbook = generate_excel(rows, headers, sheet_name="Аналитика по категориям")
    return StreamingResponse(
        iter([workbook.getvalue()]),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=category_performance.xlsx"},
    )


@router.get("/documents/tasks-summary/pdf")
def tasks_summary_pdf(
    date_from: date,
    date_to: date,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Печатная форма «Справка по задачам за период» (задание 3, PDF)."""
    pdf_file = generate_tasks_summary(db=db, user=current_user, date_from=date_from, date_to=date_to)
    return StreamingResponse(
        iter([pdf_file.getvalue()]),
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=tasks_summary_{date_from}_{date_to}.pdf"},
    )
