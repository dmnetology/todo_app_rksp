# Состав сценариев pytest (контур SQLite, как в работах №4–№6):
# каждая операция — по таблице задания 3; контур регистрации и токенов —
# как в тестах работ №4–№6 (клиент httpx поверх FastAPI TestClient).
#
# FOR UPDATE на SQLite трактуется как чтение — гонка проверяется на
# PostgreSQL-контуре демонстрацией (порядок реализации, шаг 6).

import pytest

from app.models.group_member import GroupMember, MemberKind
from app.models.task_group import GroupKind, TaskGroup

REGISTER = "/auth/register"
LOGIN = "/auth/login"
TOKEN_PASSWORD = "Password123!"


def _register(client, login: str) -> int:
    """Регистрация и логин тестового пользователя; возвращает id."""
    response = client.post(
        REGISTER,
        json={
            "first_name": "Ivan",
            "last_name": "Ivanov",
            "login": login,
            "password": TOKEN_PASSWORD,
        },
    )
    assert response.status_code == 201, response.text
    user_id = response.json()["id"]

    login_response = client.post(
        LOGIN,
        json={"login": login, "password": TOKEN_PASSWORD},
    )
    assert login_response.status_code == 200, login_response.text
    return user_id


def _auth_headers(client, login: str) -> dict[str, str]:
    login_response = client.post(
        LOGIN,
        json={"login": login, "password": TOKEN_PASSWORD},
    )
    assert login_response.status_code == 200, login_response.text
    token = login_response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def _create_task(client, headers: dict[str, str], title: str) -> int:
    """Задача владельца через контракт работы №4."""
    response = client.post(
        "/tasks",
        headers=headers,
        json={"title": title},
    )
    assert response.status_code == 201, response.text
    return response.json()["id"]


def _group_with_member(db_session, creator_id: int, executor_id: int) -> TaskGroup:
    """Группа создателя и участник — исполнитель (модели работы №3)."""
    group = TaskGroup(
        name="Учебная группа",
        kind=GroupKind.study,
        creator_id=creator_id,
    )
    db_session.add(group)
    db_session.flush()
    db_session.add(
        GroupMember(
            group_id=group.id,
            user_id=executor_id,
            kind=MemberKind.member,
        )
    )
    db_session.commit()
    return group


def test_create_assignment_success(client, db_session):
    """201; статус assigned; поручение принадлежит задаче и группе."""
    creator_id = _register(client, "creator@example.com")
    executor_id = _register(client, "executor@example.com")
    creator_headers = _auth_headers(client, "creator@example.com")
    group = _group_with_member(db_session, creator_id, executor_id)
    task_id = _create_task(client, creator_headers, "Совместная уборка")

    response = client.post(
        "/assignments",
        headers=creator_headers,
        json={
            "task_id": task_id,
            "group_id": group.id,
            "executor_id": executor_id,
        },
    )

    assert response.status_code == 201, response.text
    body = response.json()
    assert body["status"] == "assigned"
    assert body["task_id"] == task_id
    assert body["group_id"] == group.id
    assert body["executor_id"] == executor_id


def test_create_assignment_duplicate_conflict(client, db_session):
    """Повторное поручение той же задачи тому же исполнителю:
    409 {detail, error_code: "CONFLICT"} — страховка uq_task_executor."""
    creator_id = _register(client, "creator2@example.com")
    executor_id = _register(client, "executor2@example.com")
    creator_headers = _auth_headers(client, "creator2@example.com")
    group = _group_with_member(db_session, creator_id, executor_id)
    task_id = _create_task(client, creator_headers, "Первое поручение")

    payload = {"task_id": task_id, "group_id": group.id, "executor_id": executor_id}
    first = client.post("/assignments", headers=creator_headers, json=payload)
    assert first.status_code == 201, first.text

    second = client.post("/assignments", headers=creator_headers, json=payload)

    assert second.status_code == 409
    assert second.json()["error_code"] == "CONFLICT"


def test_create_assignment_executor_outsider(client, db_session):
    """Исполнитель не в группе: 400; поручений не появилось (откат)."""
    creator_id = _register(client, "creator3@example.com")
    _register(client, "member@example.com")
    outsider_id = _register(client, "outsider@example.com")
    creator_headers = _auth_headers(client, "creator3@example.com")
    group = _group_with_member(db_session, creator_id, _register(client, "member2@example.com"))
    task_id = _create_task(client, creator_headers, "Поручение постороннему")

    response = client.post(
        "/assignments",
        headers=creator_headers,
        json={
            "task_id": task_id,
            "group_id": group.id,
            "executor_id": outsider_id,
        },
    )

    assert response.status_code == 400
    assert response.json()["error_code"] == "BUSINESS_ERROR"

    listed = client.get("/assignments", headers=creator_headers)
    assert listed.status_code == 200
    assert listed.json() == []


def test_status_transition_forbidden(client, db_session):
    """assigned → done запрещён (таблица 1.2):
    400 {detail, error_code: "INVALID_TRANSITION"}."""
    creator_id = _register(client, "creator4@example.com")
    executor_id = _register(client, "executor4@example.com")
    creator_headers = _auth_headers(client, "creator4@example.com")
    group = _group_with_member(db_session, creator_id, executor_id)
    task_id = _create_task(client, creator_headers, "Запрещённый переход")

    created = client.post(
        "/assignments",
        headers=creator_headers,
        json={"task_id": task_id, "group_id": group.id, "executor_id": executor_id},
    )
    assignment_id = created.json()["id"]

    response = client.patch(
        f"/assignments/{assignment_id}/status",
        headers=creator_headers,
        json={"status": "done"},
    )

    assert response.status_code == 400
    assert response.json()["error_code"] == "INVALID_TRANSITION"


def test_status_transition_done_cascades_task(client, db_session):
    """assigned → in_progress → done: в транзакции каскада задача
    is_completed=true, completed_at проставлен."""
    creator_id = _register(client, "creator5@example.com")
    executor_id = _register(client, "executor5@example.com")
    creator_headers = _auth_headers(client, "creator5@example.com")
    group = _group_with_member(db_session, creator_id, executor_id)
    task_id = _create_task(client, creator_headers, "Переход с каскадом")

    created = client.post(
        "/assignments",
        headers=creator_headers,
        json={"task_id": task_id, "group_id": group.id, "executor_id": executor_id},
    )
    assignment_id = created.json()["id"]

    in_progress = client.patch(
        f"/assignments/{assignment_id}/status",
        headers=creator_headers,
        json={"status": "in_progress"},
    )
    assert in_progress.status_code == 200, in_progress.text

    done = client.patch(
        f"/assignments/{assignment_id}/status",
        headers=creator_headers,
        json={"status": "done"},
    )
    assert done.status_code == 200, done.text
    assert done.json()["status"] == "done"

    task = client.get(f"/tasks/{task_id}", headers=creator_headers)
    assert task.status_code == 200, task.text
    assert task.json()["is_completed"] is True
    assert task.json()["completed_at"] is not None


def test_status_terminal_is_final(client, db_session):
    """rejected — терминальный статус: повторный PATCH — 400 INVALID_TRANSITION."""
    creator_id = _register(client, "creator6@example.com")
    executor_id = _register(client, "executor6@example.com")
    creator_headers = _auth_headers(client, "creator6@example.com")
    group = _group_with_member(db_session, creator_id, executor_id)
    task_id = _create_task(client, creator_headers, "Терминальный статус")

    created = client.post(
        "/assignments",
        headers=creator_headers,
        json={"task_id": task_id, "group_id": group.id, "executor_id": executor_id},
    )
    assignment_id = created.json()["id"]

    rejected = client.patch(
        f"/assignments/{assignment_id}/status",
        headers=creator_headers,
        json={"status": "rejected"},
    )
    assert rejected.status_code == 200, rejected.text

    again = client.patch(
        f"/assignments/{assignment_id}/status",
        headers=creator_headers,
        json={"status": "in_progress"},
    )

    assert again.status_code == 400
    assert again.json()["error_code"] == "INVALID_TRANSITION"
