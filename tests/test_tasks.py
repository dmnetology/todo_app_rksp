import uuid

from datetime import datetime, UTC

import pytest


def create_category(client, headers, name=None):
    """
    Создаёт категорию и возвращает её id.
    Если имя не передано, генерируется уникальное.
    """
    if name is None:
        name = f"Category {uuid.uuid4().hex[:8]}"

    response = client.post(
        "/categories",
        headers=headers,
        json={"name": name},
    )
    return response.json()["id"]


def create_task(
    client,
    headers,
    category_id=None,
    title="Сделать проект",
    description="Реализовать backend",
    priority="high",
    estimated_minutes=120,
):
    """
    Создаёт задачу и возвращает полный response.

    Параметр category_id необязательный:
    - если передан, задача будет привязана к категории;
    - если нет, задача создастся без категории.
    """
    response = client.post(
        "/tasks",
        headers=headers,
        json={
            "title": title,
            "description": description,
            "category_id": category_id,
            "priority": priority,
            "estimated_minutes": estimated_minutes,
        },
    )
    return response


# Данные для тестирования создания задач
CREATE_TASK_TEST_DATA = [
    ("Сделать проект", "high", 120),      # высший приоритет, 2 часа
    ("Подготовить отчет", "medium", 90),  # средний приоритет, 1.5 часа
    ("Написать документацию", "low", 180), # низкий приоритет, 3 часа
    ("Провести код-ревью", "high", 60),    # высший приоритет, 1 час
]

# Данные для тестирования обновления задач
UPDATE_TASK_TEST_DATA = [
    ("Обновленная задача", "medium"),      # новый заголовок и средний приоритет
    ("Срочная задача", "high"),            # новый заголовок и высокий приоритет
    ("Фоновая задача", "low"),             # новый заголовок и низкий приоритет
]

# Данные для тестирования статуса задач
TASK_STATUS_TEST_DATA = [
    (True, 90, True, 90),    # выполнена, 90 минут
    (True, 120, True, 120),  # выполнена, 120 минут
    (False, 0, False, None), # не выполнена
]

# Данные для фильтрации задач
FILTER_TASKS_TEST_DATA = [
    ("true", 1, True),    # фильтр по выполненным
    ("false", 0, False),  # фильтр по невыполненным
]

# Данные для тестирования ошибок валидации
VALIDATION_ERROR_TEST_DATA = [
    ("A", "high"),       # слишком короткий заголовок (менее 3 символов)
    ("", "high"),        # пустой заголовок
    ("   ", "medium"),   # заголовок из пробелов
]


@pytest.mark.parametrize("title,priority,estimated_minutes", CREATE_TASK_TEST_DATA)
def test_create_task(client, auth_headers, title, priority, estimated_minutes):
    """
    Тест создания задачи.

    Сценарий:
    1. Создаём категорию.
    2. Создаём задачу, привязанную к этой категории.
    3. Проверяем статус 201 и корректные атрибуты задачи.
    """
    category_id = create_category(client, auth_headers)

    response = create_task(
        client,
        auth_headers,
        category_id,
        title=title,
        priority=priority,
        estimated_minutes=estimated_minutes,
    )

    assert response.status_code == 201
    assert response.json()["title"] == title
    assert response.json()["priority"] == priority
    assert response.json()["estimated_minutes"] == estimated_minutes


def test_get_tasks(client, auth_headers):
    """
    Тест получения списка задач.

    Сценарий:
    1. Создаём три задачи с разными приоритетами (две — в одной категории).
    2. Запрашиваем список с сортировкой по приоритету.
    3. Проверяем метаданные конверта, порядок high → medium → low
       и загрузку категории рядом с задачей (joinedload).
    """
    category_id = create_category(client, auth_headers)
    create_task(client, auth_headers, category_id=category_id, title="Фоновая задача", priority="low")
    create_task(client, auth_headers, category_id=category_id, title="Сделать проект", priority="high")
    create_task(client, auth_headers, title="Подготовить отчет", priority="medium")

    response = client.get("/tasks?sort_by=priority", headers=auth_headers)

    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 3
    assert data["page"] == 1
    assert data["per_page"] == 10
    assert data["total_pages"] == 1
    assert [t["priority"] for t in data["items"]] == ["high", "medium", "low"]
    assert data["items"][0]["category"]["id"] == category_id


def test_get_task_by_id(client, auth_headers):
    """
    Тест получения задачи по идентификатору.

    Сценарий:
    1. Создаём задачу.
    2. Берём её id.
    3. Запрашиваем задачу по этому id.
    4. Проверяем, что сервер вернул нужную задачу.
    """
    created = create_task(client, auth_headers)
    task_id = created.json()["id"]

    response = client.get(f"/tasks/{task_id}", headers=auth_headers)

    assert response.status_code == 200
    assert response.json()["id"] == task_id


@pytest.mark.parametrize("new_title,new_priority", UPDATE_TASK_TEST_DATA)
def test_update_task(client, auth_headers, new_title, new_priority):
    """
    Тест обновления задачи.

    Сценарий:
    1. Создаём задачу.
    2. Получаем её id.
    3. Отправляем PUT-запрос с новыми данными.
    4. Проверяем, что title и priority обновились.
    """
    created = create_task(client, auth_headers)
    task_id = created.json()["id"]

    response = client.put(
        f"/tasks/{task_id}",
        headers=auth_headers,
        json={
            "title": new_title,
            "priority": new_priority,
        },
    )

    assert response.status_code == 200
    assert response.json()["title"] == new_title
    assert response.json()["priority"] == new_priority


@pytest.mark.parametrize("is_completed,actual_minutes,expected_completed,expected_actual", TASK_STATUS_TEST_DATA)
def test_update_task_status(
    client,
    auth_headers,
    is_completed,
    actual_minutes,
    expected_completed,
    expected_actual,
):
    """
    Тест изменения статуса задачи.

    Сценарий:
    1. Создаём задачу.
    2. Отмечаем её как завершённую/незавершённую.
    3. Проверяем is_completed и actual_minutes.
    """
    created = create_task(client, auth_headers)
    task_id = created.json()["id"]

    payload = {"is_completed": is_completed}
    if is_completed:
        payload["actual_minutes"] = actual_minutes

    response = client.patch(
        f"/tasks/{task_id}/status",
        headers=auth_headers,
        json=payload,
    )

    assert response.status_code == 200
    assert response.json()["is_completed"] == expected_completed
    assert response.json()["actual_minutes"] == expected_actual


def test_delete_task(client, auth_headers):
    """
    Тест удаления задачи.

    Сценарий:
    1. Создаём задачу.
    2. Удаляем её.
    3. Ожидаем статус 204 No Content.
    """
    created = create_task(client, auth_headers)
    task_id = created.json()["id"]

    response = client.delete(
        f"/tasks/{task_id}",
        headers=auth_headers,
    )

    assert response.status_code == 204


def test_task_not_found(client, auth_headers):
    """
    Тест обработки несуществующей задачи.

    Запрос к невалидному id вернёт 404 Not Found
    в едином формате бизнес-ошибок с error_code.
    """
    response = client.get("/tasks/999", headers=auth_headers)

    assert response.status_code == 404
    assert response.json()["error_code"] == "NOT_FOUND"


@pytest.mark.parametrize("title,priority", VALIDATION_ERROR_TEST_DATA)
def test_task_validation_error(client, auth_headers, title, priority):
    """
    Тест ошибки валидации.

    Передаём некорректное название задачи и ожидаем 422 Unprocessable Entity.
    """
    response = client.post(
        "/tasks",
        headers=auth_headers,
        json={
            "title": title,
            "priority": priority,
        },
    )

    assert response.status_code == 422


@pytest.mark.parametrize("is_completed_param,expected_count,expected_status", FILTER_TASKS_TEST_DATA)
def test_filter_tasks_by_status(client, auth_headers, is_completed_param, expected_count, expected_status):
    """
    Тест фильтрации задач по статусу.

    Сценарий:
    1. Создаём задачу.
    2. Отмечаем её выполненной.
    3. Запрашиваем только завершённые/незавершённые задачи.
    4. Проверяем, что фильтрация работает корректно.
    """
    created = create_task(client, auth_headers)
    task_id = created.json()["id"]

    # Помечаем задачу как выполненную
    client.patch(
        f"/tasks/{task_id}/status",
        headers=auth_headers,
        json={
            "is_completed": True,
            "actual_minutes": 80,
        },
    )

    response = client.get(
        f"/tasks?is_completed={is_completed_param}",
        headers=auth_headers,
    )

    assert response.status_code == 200
    data = response.json()
    assert len(data["items"]) == expected_count
    if expected_count > 0:
        assert data["items"][0]["is_completed"] == expected_status


def test_ai_estimate(client, auth_headers):
    """
    Тест AI-прогноза времени.

    Сценарий:
    1. Создаём задачу.
    2. Помечаем её выполненной и указываем фактическое время.
    3. Запрашиваем прогноз по AI-эндпоинту.
    4. Проверяем, что predicted_minutes совпадает с ожидаемым значением.
    """
    category_id = create_category(client, auth_headers)

    created = create_task(client, auth_headers, category_id=category_id)
    task_id = created.json()["id"]
    task_title = created.json()["title"]

    client.patch(
        f"/tasks/{task_id}/status",
        headers=auth_headers,
        json={
            "is_completed": True,
            "actual_minutes": 100,
        },
    )

    response = client.get(
        "/tasks/ai/estimate",
        headers=auth_headers,
        params={
            "title": task_title,
            "category_id": category_id,
        },
    )

    assert response.status_code == 200
    assert response.json()["predicted_minutes"] == 100


def test_ai_estimate_by_exact_title(client, auth_headers):
    """
    Если есть завершённые задачи с точным совпадением title,
    прогноз должен считаться по ним.
    """
    category_id = create_category(client, auth_headers)
    task_1 = create_task(client, auth_headers, category_id=category_id, title="Сделать отчет").json()
    task_2 = create_task(client, auth_headers, category_id=category_id, title="Сделать отчет").json()
    task_3 = create_task(client, auth_headers, category_id=category_id, title="Другая задача").json()

    client.patch(
        f"/tasks/{task_1['id']}/status",
        headers=auth_headers,
        json={"is_completed": True, "actual_minutes": 80},
    )
    client.patch(
        f"/tasks/{task_2['id']}/status",
        headers=auth_headers,
        json={"is_completed": True, "actual_minutes": 100},
    )
    client.patch(
        f"/tasks/{task_3['id']}/status",
        headers=auth_headers,
        json={"is_completed": True, "actual_minutes": 300},
    )

    response = client.get(
        "/tasks/ai/estimate",
        headers=auth_headers,
        params={
            "title": "Сделать отчет",
            "category_id": category_id,
        },
    )

    assert response.status_code == 200
    assert response.json()["predicted_minutes"] == 90


def test_ai_estimate_by_similar_title(client, auth_headers):
    """
    Если точного совпадения нет, но есть похожие названия,
    прогноз должен считаться по похожим задачам.
    """
    category_id = create_category(client, auth_headers)
    task_1 = create_task(client, auth_headers, category_id=category_id, title="Тренировка на ноги").json()
    task_2 = create_task(client, auth_headers, category_id=category_id, title="Тренировка на ноги").json()
    task_3 = create_task(client, auth_headers, category_id=category_id, title="Тренировка на руки").json()

    client.patch(
        f"/tasks/{task_1['id']}/status",
        headers=auth_headers,
        json={"is_completed": True, "actual_minutes": 50},
    )
    client.patch(
        f"/tasks/{task_2['id']}/status",
        headers=auth_headers,
        json={"is_completed": True, "actual_minutes": 70},
    )
    client.patch(
        f"/tasks/{task_3['id']}/status",
        headers=auth_headers,
        json={"is_completed": True, "actual_minutes": 300},
    )

    response = client.get(
        "/tasks/ai/estimate",
        headers=auth_headers,
        params={
            "title": "Тренировка на    ногу",
            "category_id": category_id,
        },
    )

    assert response.status_code == 200
    assert response.json()["predicted_minutes"] == 60


def test_ai_estimate_by_category(client, auth_headers):
    """
    Если совпадений по title нет, но передан category_id,
    прогноз должен считаться по задачам этой категории.
    """
    category_id = create_category(client, auth_headers, name="Category A")
    other_category_id = create_category(client, auth_headers, name="Category B")

    task_1 = create_task(
        client,
        auth_headers,
        category_id=category_id,
        title="Task one",
    ).json()
    task_2 = create_task(
        client,
        auth_headers,
        category_id=category_id,
        title="Task two",
    ).json()
    task_3 = create_task(
        client,
        auth_headers,
        category_id=other_category_id,
        title="Another task",
    ).json()

    client.patch(
        f"/tasks/{task_1['id']}/status",
        headers=auth_headers,
        json={"is_completed": True, "actual_minutes": 100},
    )
    client.patch(
        f"/tasks/{task_2['id']}/status",
        headers=auth_headers,
        json={"is_completed": True, "actual_minutes": 140},
    )
    client.patch(
        f"/tasks/{task_3['id']}/status",
        headers=auth_headers,
        json={"is_completed": True, "actual_minutes": 500},
    )

    response = client.get(
        "/tasks/ai/estimate",
        headers=auth_headers,
        params={
            "title": "completely different title",
            "category_id": category_id,
        },
    )

    assert response.status_code == 200
    assert response.json()["predicted_minutes"] == 120


def test_ai_estimate_by_user_average(client, auth_headers):
    """
    Если нет совпадений по title и category_id не помогает,
    прогноз должен считаться по всем завершённым задачам пользователя.
    """
    category_id = create_category(client, auth_headers)
    task_1 = create_task(client, auth_headers, title="Task one").json()
    task_2 = create_task(client, auth_headers, title="Task two").json()

    client.patch(
        f"/tasks/{task_1['id']}/status",
        headers=auth_headers,
        json={"is_completed": True, "actual_minutes": 30},
    )
    client.patch(
        f"/tasks/{task_2['id']}/status",
        headers=auth_headers,
        json={"is_completed": True, "actual_minutes": 90},
    )

    response = client.get(
        "/tasks/ai/estimate",
        headers=auth_headers,
        params={
            "title": "unknown title",
            "category_id": category_id,
        },
    )

    assert response.status_code == 200
    assert response.json()["predicted_minutes"] == 60


# --- Серверная фильтрация, поиск, статистика и отчёты (работа №6) ---


def test_filter_by_category(client, auth_headers):
    """
    Точное совпадение по связи: фильтр category_id возвращает
    только задачи этой категории пользователя.
    """
    category_id = create_category(client, auth_headers)
    create_task(client, auth_headers, category_id=category_id)
    create_task(client, auth_headers, title="Без категории")

    response = client.get(f"/tasks?category_id={category_id}", headers=auth_headers)

    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 1
    assert data["items"][0]["category_id"] == category_id


def test_filter_by_category_without_matches(client, auth_headers):
    """
    Фильтр по несуществующей связи возвращает пустую страницу,
    а не чужие данные — изоляция владельца.
    """
    create_task(client, auth_headers)

    response = client.get("/tasks?category_id=999999", headers=auth_headers)

    assert response.status_code == 200
    assert response.json()["items"] == []


def test_filter_by_priority(client, auth_headers):
    """
    Точное совпадение по перечислению: фильтр priority=high
    оставляет только высокие приоритеты.
    """
    create_task(client, auth_headers, title="Сделать проект", priority="high")
    create_task(client, auth_headers, title="Подготовить отчет", priority="medium")

    response = client.get("/tasks?priority=high", headers=auth_headers)

    assert response.status_code == 200
    items = response.json()["items"]
    assert len(items) == 1
    assert items[0]["priority"] == "high"


def test_filter_by_due_range(client, auth_headers):
    """
    Диапазонная фильтрация по сроку выполнения:
    все элементы страницы лежат в границах due_after..due_before.
    """
    client.post(
        "/tasks",
        headers=auth_headers,
        json={
            "title": "Задача со сроком",
            "due_date": "2090-01-01T00:00:00",
            "priority": "high",
            "estimated_minutes": 30,
        },
    )
    create_task(client, auth_headers, title="Без срока")

    response = client.get(
        "/tasks?due_after=2089-01-01T00:00:00&due_before=2091-01-01T00:00:00",
        headers=auth_headers,
    )

    assert response.status_code == 200
    items = response.json()["items"]
    assert len(items) == 1
    assert items[0]["due_date"].startswith("2090-01-01")


def test_search_by_title_and_description(client, auth_headers):
    """
    Поиск ILIKE по двум текстовым полям через ИЛИ:
    совпадение в title или description находит задачу.
    """
    create_task(client, auth_headers, title="Купить продукты", description="молоко и хлеб")
    create_task(client, auth_headers, title="Написать отчёт", description=None)

    response = client.get("/tasks?search=продукты", headers=auth_headers)

    assert response.status_code == 200
    items = response.json()["items"]
    assert len(items) == 1
    assert items[0]["title"] == "Купить продукты"

    response = client.get("/tasks?search=молоко", headers=auth_headers)

    assert response.status_code == 200
    items = response.json()["items"]
    assert len(items) == 1
    assert items[0]["title"] == "Купить продукты"


def test_sort_order_desc(client, auth_headers):
    """
    Параметр sort_order: направление desc возвращает
    последнюю созданную задачу первой.
    """
    create_task(client, auth_headers, title="Первая")
    create_task(client, auth_headers, title="Вторая")

    response = client.get("/tasks?sort_by=created_at&sort_order=desc", headers=auth_headers)

    assert response.status_code == 200
    items = response.json()["items"]
    assert items[0]["title"] == "Вторая"


def test_tasks_stats(client, auth_headers):
    """
    Статистика: счётчики согласуются, суммы и среднее считаются
    по задачам пользователя, группировки наполнены.
    """
    category_id = create_category(client, auth_headers, name="Статистика")
    created = create_task(
        client,
        auth_headers,
        category_id=category_id,
        title="Сделать проект",
        priority="high",
    )
    task_id = created.json()["id"]
    client.patch(
        f"/tasks/{task_id}/status",
        headers=auth_headers,
        json={"is_completed": True, "actual_minutes": 40},
    )
    create_task(
        client,
        auth_headers,
        title="Подготовить отчет",
        priority="medium",
        estimated_minutes=60,
    )

    response = client.get("/tasks/stats", headers=auth_headers)

    assert response.status_code == 200
    stats = response.json()
    assert stats["total_tasks"] == 2
    assert stats["completed_tasks"] == 1
    assert stats["active_tasks"] == 1
    assert stats["total_tasks"] == stats["completed_tasks"] + stats["active_tasks"]
    assert stats["completion_rate"] == 0.5
    assert stats["planned_minutes"] == 180
    assert stats["actual_minutes"] == 40
    assert stats["avg_actual_minutes"] == 40
    assert {row["priority"]: row["count"] for row in stats["by_priority"]} == {
        "high": 1,
        "medium": 1,
    }
    assert {row["name"]: row["count"] for row in stats["by_category"]}["Статистика"] == 1


def test_report_by_month(client, auth_headers):
    """
    Отчёт «выполнено по месяцам»: строка текущего месяца
    содержит только что выполненную задачу (YYYY-MM).
    """
    month_before = datetime.now(UTC).strftime("%Y-%m")

    created = create_task(client, auth_headers)
    task_id = created.json()["id"]
    client.patch(
        f"/tasks/{task_id}/status",
        headers=auth_headers,
        json={"is_completed": True, "actual_minutes": 30},
    )

    response = client.get("/tasks/report/by-month", headers=auth_headers)
    month_after = datetime.now(UTC).strftime("%Y-%m")

    assert response.status_code == 200
    rows = response.json()
    assert len(rows) == 1
    assert rows[0]["month"] in {month_before, month_after}
    assert rows[0]["completed"] == 1


def test_report_top_categories(client, auth_headers):
    """
    Отчёт «топ категорий»: группы упорядочены по числу задач,
    вместе с категорией возвращается суммарное фактическое время.
    """
    category_1 = create_category(client, auth_headers, name="Учёба")
    category_2 = create_category(client, auth_headers, name="Спорт")

    task_1 = create_task(client, auth_headers, category_id=category_1, title="Задача 1")
    create_task(client, auth_headers, category_id=category_1, title="Задача 2")
    create_task(client, auth_headers, category_id=category_2, title="Задача 3")

    client.patch(
        f"/tasks/{task_1.json()['id']}/status",
        headers=auth_headers,
        json={"is_completed": True, "actual_minutes": 30},
    )

    response = client.get("/tasks/report/top-categories", headers=auth_headers)

    assert response.status_code == 200
    rows = response.json()
    assert len(rows) == 2
    assert rows[0]["name"] == "Учёба"
    assert rows[0]["tasks"] == 2
    assert rows[0]["minutes"] == 30
    assert rows[1]["name"] == "Спорт"