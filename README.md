# ToDo App — система управления задачами (Task Tracker)

Клиент-серверное приложение для управления задачами: личные списки дел и совместная работа
(группы, участники, поручения), категории и приоритеты, фильтрация и поиск, аналитика
и отчёты с экспортом в CSV/Excel/PDF, прогноз времени выполнения через LLM и синхронизация
с Яндекс.Диском.

## Возможности

**Backend (REST API):**

- учётные записи: регистрация, вход, пара JWT-токенов (access + refresh), роль пользователя в access-токене;
- задачи: CRUD, смена статуса, категории, приоритеты, сроки, фактическое/оценённое время;
- категории: CRUD с уникальностью имени в рамках пользователя;
- выборка задач: фильтры (статус, категория, приоритет, диапазон сроков), регистронезависимый поиск,
  сортировка по белому списку полей, серверная пагинация с метаданными;
- совместное планирование: группы и участники, поручения со статусами и переходами
  (assigned → in_progress → done / rejected), каскадное завершение задачи, проверка прав и конфликтов;
- уведомления в реальном времени: SSE-поток событий;
- аналитика и отчёты: KPI дашборда, график выполнения, отчёт по категориям, экспорт CSV (с BOM), Excel, PDF;
- административный список учётных записей (роль admin);
- прогноз времени выполнения задачи: DeepSeek через OpenRouter, при недоступности LLM —
  эвристический алгоритм (точные совпадения, fuzzy-поиск, статистика по категории);
- экспорт и импорт задач на Яндекс.Диск.

**Frontend (SPA):**

- вход и регистрация, защищённые маршруты, выход;
- список задач: фильтры, поиск (с отсрочкой), сортировка кликом по заголовку, пагинация,
  состояние фильтров синхронизируется с URL;
- форма создания/редактирования задачи, карточка задачи, управление категориями;
- дашборд: KPI-карточки, график выполнения, выбор периода, автообновление по SSE;
- аналитика по категориям и экспорт отчётов из интерфейса;
- всплывающие уведомления, автоматическое обновление токена при 401.

## Технологии

| Часть       | Технологии                                                                                          |
|-------------|-----------------------------------------------------------------------------------------------------|
| Backend     | Python 3.12, FastAPI, SQLAlchemy 2, Alembic, PostgreSQL 16, JWT (python-jose, passlib), pydantic    |
| Frontend    | React 19, Vite, React Router, Context API, Recharts, CSS Modules                                    |
| Инфраструкт.| Docker, Docker Compose, pytest (SQLite)                                                             |
| Интеграции  | DeepSeek (LLM через OpenRouter API), Яндекс.Диск API, SSE                                           |

## Структура проекта

    todo_app/
    ├── app/                       # Backend (FastAPI)
    │   ├── api/
    │   │   ├── deps.py            # зависимости: текущий пользователь, require_role
    │   │   └── routes/            # auth, categories, tasks, sync, assignments, events, admin
    │   ├── core/                  # config, security (JWT), exceptions, events (SSE-брокер)
    │   ├── db/                    # сессия SQLAlchemy, метаданные моделей
    │   ├── models/                # 7 сущностей: users, roles, categories, tasks, task_groups, group_members, assignments
    │   ├── schemas/               # Pydantic-схемы запросов/ответов
    │   ├── services/              # бизнес-логика: tasks, assignments, ai, yandex_disk
    │   └── reports/               # отчётный модуль: router, schemas, services, generators, templates
    ├── alembic/                   # миграции базы данных
    ├── tests/                     # pytest-тесты (SQLite, PostgreSQL не требуется)
    ├── frontend/                  # SPA (React + Vite)
    │   └── src/
    │       ├── api/               # HTTP-клиент (fetch) и клиенты разделов
    │       ├── components/        # ui, layout, list, reports, notification, ProtectedRoute
    │       ├── context/           # TaskContext, AuthContext
    │       ├── hooks/             # useDebounce
    │       ├── pages/             # Home, List, TaskForm, Details, Categories, Login, Register, dashboard, reports, NotFound
    │       └── utils/             # authStorage, SSE-подписка, обработка ошибок
    ├── alembic.ini
    ├── Dockerfile                 # образ API (python:3.12-slim)
    ├── docker-compose.yml
    ├── requirements.txt
    └── .env.example

## Быстрый старт

Требования: Docker с Docker Compose (для backend) и Node.js 18+ (для frontend).

### 1. Окружение

Скопировать `.env.example` в `.env` и заполнить ключи:

    SECRET_KEY=<случайная строка>
    OPENROUTER_API_KEY=<ключ OpenRouter>
    YANDEX_DISK_TOKEN=<OAuth-токен Яндекс.Диска>

Windows: `Copy-Item .env.example .env`, Linux/macOS: `cp .env.example .env`.

### 2. Backend

    docker compose up --build

При старте контейнер автоматически применяет миграции (`alembic upgrade head`) и заполняет
справочник ролей, затем запускает API.

- API: http://localhost:8009
- Swagger UI: http://localhost:8009/docs
- ReDoc: http://localhost:8009/redoc

Проверка доступности: `GET http://localhost:8009/health`.

### 3. Frontend
Стартует в контейнере, запуск управляется docker compose.

Ручной запуск непосредственно в системе:
```bash
    cd frontend
    npm install
    npm run dev
```

Приложение: http://localhost:5173. Адрес API задан в `frontend/src/api/client.js`
(по умолчанию `http://localhost:8009`).

### Запуск без Docker

Нужен локальный PostgreSQL. В `.env` указать подключение по `localhost` (в docker-сети
api использует хост `db` независимо от `.env`), затем:

    alembic upgrade head
    uvicorn app.main:app --reload

## Переменные окружения

| Переменная                       | Назначение                                                       |
|----------------------------------|------------------------------------------------------------------|
| `PROJECT_NAME`                   | Название приложения                                              |
| `DATABASE_URL`                   | Строка подключения к PostgreSQL                                  |
| `SECRET_KEY`                     | Секретный ключ подписи JWT (укажите собственный)                 |
| `ALGORITHM`                      | Алгоритм подписи токенов                                         |
| `ACCESS_TOKEN_EXPIRE_MINUTES`    | Время жизни access-токена (минуты)                               |
| `REFRESH_TOKEN_EXPIRE_DAYS`      | Время жизни refresh-токена (дни)                                 |
| `OPENROUTER_API_KEY`             | Ключ DeepSeek через OpenRouter                                   |
| `DEEPSEEK_MODEL`                 | Модель (по умолчанию `deepseek/deepseek-chat`)                   |
| `YANDEX_DISK_TOKEN`              | OAuth-токен Яндекс.Диска                                         |

## Тесты

Тесты выполняются на SQLite (`test.db` пересоздаётся на каждый тест) — Docker и PostgreSQL не нужны:

    python -m venv venv
    venv\Scripts\pip install -r requirements.txt      # Windows (Linux/macOS: venv/bin/pip)
    venv\Scripts\python -m pytest

## API

Основные разделы (полная спецификация — `/docs`):

| Раздел              | Эндпоинты                                                                                             |
|---------------------|--------------------------------------------------------------------------------------------------------|
| Аутентификация      | `POST /auth/register`, `POST /auth/login`, `POST /auth/refresh`, `GET /auth/me`                        |
| Категории           | `GET /categories`, `POST /categories`, `PUT /categories/{id}`, `DELETE /categories/{id}`               |
| Задачи              | `POST /tasks`, `GET /tasks/{id}`, `PUT /tasks/{id}`, `DELETE /tasks/{id}`, `PATCH /tasks/{id}/status`  |
| Выборка задач       | `GET /tasks` — фильтры `is_completed`, `category_id`, `priority`, `due_after`/`due_before`, поиск `search`, `sort_by`/`sort_order`, пагинация `page`/`per_page` (ответ — конверт `{items, total, page, per_page, total_pages}`) |
| Статистика          | `GET /tasks/stats`, `GET /tasks/report/by-month`, `GET /tasks/report/top-categories`                   |
| Прогноз (AI)        | `GET /tasks/ai/estimate?title=...&category_id=...`                                                     |
| Поручения           | `GET /assignments`, `POST /assignments`, `PATCH /assignments/{id}/status`                              |
| Уведомления (SSE)   | `GET /events/notifications` (Bearer-токен в заголовке)                                                 |
| Администрирование   | `GET /admin/users` (только роль admin)                                                                 |
| Дашборд             | `GET /reports/dashboard/kpi`, `GET /reports/dashboard/completion-chart`, `GET /reports/dashboard/top-categories` |
| Аналитика и экспорт | `GET /reports/analytics/category-performance`, `.../csv`, `.../excel`, `GET /reports/documents/tasks-summary/pdf` |
| Яндекс.Диск         | `POST /sync/export` (файл `disk:/todo_tasks.json`), `GET /sync/import` (полностью заменяет задачи)     |
| Health              | `GET /health`                                                                                          |

Ошибки возвращаются в едином формате `{"detail": "...", "error_code": "..."}`.
Без токена или с истёкшим токеном — 401; недостаточная роль — 403; чужие данные и
несуществующие объекты — 404; конфликты (например, дубликат поручения) — 409;
нарушение бизнес-правил — 400.

## Роли и доступ

Роли хранятся в справочнике `roles` и образуют иерархию: **user < organizer < admin**.
Ограниченные эндпоинты проверяют уровень роли (`require_role`): доступен уровень из
параметра и выше. При регистрации пользователь получает роль `user`; текущая роль
выдаётся вместе с access-токеном и хранится на клиенте в `localStorage` (ключ `auth_tokens`).

Примечание к PDF: генерация печатной формы использует WeasyPrint, которому нужны системные
библиотеки (на Windows — пакет GTK). Без них PDF-эндпоинт отвечает сообщением о недоступности
генератора, остальное приложение работает штатно.

## Разработка

- ветки: `feature/<суть>`, слияние через pull request в `main`;
- миграции: после изменения моделей — `docker compose exec api alembic revision --autogenerate -m "<название>"`,
  применить: `docker compose exec api alembic upgrade head` (либо перезапуск контейнера — он применяет их сам);
- линтер frontend: `npm run lint` (из `frontend/`).
