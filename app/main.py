from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, HTMLResponse

from app.core.exceptions import BusinessError

from app.api.routes.auth import router as auth_router
from app.api.routes.categories import router as categories_router
from app.api.routes.tasks import router as tasks_router
from app.core.config import settings

from app.api.routes.sync import router as sync_router
from app.api.routes.assignments import router as assignments_router
from app.api.routes.events import router as events_router
from app.api.routes.admin import router as admin_router

from app.reports.router import router as reports_router

from fastapi.middleware.cors import CORSMiddleware

# Создаём экземпляр FastAPI-приложения.
#
# Здесь задаются основные метаданные приложения:
# - title: название API, которое будет видно в Swagger UI;
# - description: краткое описание проекта;
# - version: версия API.
#
# redoc_url=None: встроенная страница ReDoc подключает бандл redoc@next
# с CDN; свежий бандл содержит import.meta в классическом <script> и не
# исполняется (Uncaught SyntaxError), страница остаётся пустой. Ниже
# /redoc переопределяется страницей с проверенным бандлом redoc@2.5.0.
app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Backend API для приложения: Управление задачами (To-Do App)",
    version="1.0.0",
    redoc_url=None,
)

# Проверенный бандл ReDoc (последняя версия без import.meta)
# в классическом <script>.
REDOC_BUNDLE_URL = "https://cdn.jsdelivr.net/npm/redoc@2.5.0/bundles/redoc.standalone.js"


@app.get("/redoc", include_in_schema=False)
def redoc_page():
    """Отдаёт страницу ReDoc с фиксированной версией бандла рендерера."""
    return HTMLResponse(
        f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1">
<link href="https://fonts.googleapis.com/css?family=Montserrat:300,400,700|Roboto:300,400,700" rel="stylesheet">
<title>{settings.PROJECT_NAME} - ReDoc</title>
<style>
body {{
    margin: 0;
    padding: 0;
}}
</style>
</head>
<body>
<redoc spec-url="/openapi.json"></redoc>
<noscript>ReDoc requires Javascript to function. Please enable it to browse the documentation.</noscript>
<script src="{REDOC_BUNDLE_URL}"></script>
</body>
</html>"""
    )


@app.exception_handler(BusinessError)
async def business_error_handler(request: Request, exc: BusinessError):
    """
    Единый формат бизнес-ошибок: {detail, error_code, extra} — слайд 9.
    HTTP-код подбирается по типу исключения.
    """
    status_map = {
        "NOT_FOUND": 404,
        "CONFLICT": 409,
        "BUSINESS_ERROR": 400,
        "INVALID_TRANSITION": 400,
    }
    body: dict = {"detail": exc.detail, "error_code": exc.error_code}
    extra = getattr(exc, "entity", None)
    if extra is not None and hasattr(exc, "entity_id"):
        body["entity"] = exc.entity
        body["id"] = exc.entity_id
    if hasattr(exc, "field"):
        body["field"] = exc.field
    return JSONResponse(status_code=status_map[exc.error_code], content=body)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health_check():
    """
    Проверяет работоспособность приложения.

    Это простой технический эндпоинт, который можно использовать:
    - для проверки, что сервис запущен;
    - для health-check в Docker/Kubernetes;
    - для мониторинга доступности API.

    Если приложение работает корректно, возвращается статус ok.
    """
    return {"status": "ok"}

# Подключаем роутеры всех основных разделов API.
#
# Каждый роутер отвечает за отдельную область подзадач:
# - auth_router - аутентификация и регистрация;
# - categories_router - категории задач;
# - tasks_router - задачи и прогноз времени.
# - sync_router - синхронизация с внешним хранилищем;
# - assignments_router - поручения (бизнес-операции, работа №10);
# - events_router - SSE-канал уведомлений;
# - admin_router - учётные записи для администратора (ФТ 13);
# - reports_router - отчётный модуль.

app.include_router(auth_router)
app.include_router(categories_router)
app.include_router(tasks_router)
app.include_router(sync_router)
app.include_router(assignments_router)
app.include_router(events_router)
app.include_router(admin_router)
app.include_router(reports_router)
