# Регрессия IDOR (таблица 2.1 работы №14): user1 владеет объектами,
# user2 действует чужим токеном. Тезис каждого теста: чужое —
# 404 {detail, error_code NOT_FOUND}, факт существования чужого
# не раскрывается (работы №4–№5).

REGISTER = "/auth/register"
LOGIN = "/auth/login"
PASSWORD = "Password123!"


def _register_and_token(client, login: str) -> tuple[int, dict[str, str]]:
    """Регистрация и логин пользователя; (id, заголовок авторизации)."""
    response = client.post(
        REGISTER,
        json={
            "first_name": "Ivan",
            "last_name": "Ivanov",
            "login": login,
            "password": PASSWORD,
        },
    )
    assert response.status_code == 201, response.text
    user_id = response.json()["id"]

    login_response = client.post(
        LOGIN,
        json={"login": login, "password": PASSWORD},
    )
    assert login_response.status_code == 200, login_response.text
    token = login_response.json()["access_token"]
    return user_id, {"Authorization": f"Bearer {token}"}


def _task_payload(category_id: int | None = None) -> dict:
    payload = {"title": "Задача user1", "estimated_minutes": 30}
    if category_id is not None:
        payload["category_id"] = category_id
    return payload


def test_user2_cannot_read_foreign_task(client):
    # 1) user1: POST /tasks → id
    # 2) user2: GET /tasks/{id} → 404 {detail, error_code: "NOT_FOUND"}
    _, user1_headers = _register_and_token(client, "user1@example.com")
    _, user2_headers = _register_and_token(client, "user2@example.com")

    created = client.post("/tasks", headers=user1_headers, json=_task_payload())
    assert created.status_code == 201, created.text
    task_id = created.json()["id"]

    response = client.get(f"/tasks/{task_id}", headers=user2_headers)

    assert response.status_code == 404
    body = response.json()
    assert body["error_code"] == "NOT_FOUND"
    assert body["detail"]


def test_user2_cannot_update_foreign_task(client):
    # user2: PUT /tasks/{id} → 404; тело задачи не изменилось (GET user1)
    _, user1_headers = _register_and_token(client, "user3@example.com")
    _, user2_headers = _register_and_token(client, "user4@example.com")

    created = client.post("/tasks", headers=user1_headers, json=_task_payload())
    task_id = created.json()["id"]

    response = client.put(
        f"/tasks/{task_id}",
        headers=user2_headers,
        json={"title": "Захват чужой задачи"},
    )
    assert response.status_code == 404
    assert response.json()["error_code"] == "NOT_FOUND"

    unchanged = client.get(f"/tasks/{task_id}", headers=user1_headers)
    assert unchanged.json()["title"] == "Задача user1"


def test_user2_cannot_change_status_of_foreign_task(client):
    # user2: PATCH /tasks/{id}/status → 404
    _, user1_headers = _register_and_token(client, "user5@example.com")
    _, user2_headers = _register_and_token(client, "user6@example.com")

    created = client.post("/tasks", headers=user1_headers, json=_task_payload())
    task_id = created.json()["id"]

    response = client.patch(
        f"/tasks/{task_id}/status",
        headers=user2_headers,
        json={"is_completed": True},
    )

    assert response.status_code == 404
    assert response.json()["error_code"] == "NOT_FOUND"


def test_user2_cannot_delete_foreign_task(client):
    # user2: DELETE /tasks/{id} → 404; задача остаётся у user1
    _, user1_headers = _register_and_token(client, "user7@example.com")
    _, user2_headers = _register_and_token(client, "user8@example.com")

    created = client.post("/tasks", headers=user1_headers, json=_task_payload())
    task_id = created.json()["id"]

    response = client.delete(f"/tasks/{task_id}", headers=user2_headers)
    assert response.status_code == 404
    assert response.json()["error_code"] == "NOT_FOUND"

    remains = client.get(f"/tasks/{task_id}", headers=user1_headers)
    assert remains.status_code == 200
    assert remains.json()["id"] == task_id


def test_foreign_category_in_create_is_not_found(client):
    # user2: POST /tasks c категорией user1 → 404
    # (validate_category_owner — работа №5)
    _, user1_headers = _register_and_token(client, "user9@example.com")
    _, user2_headers = _register_and_token(client, "user10@example.com")

    created_category = client.post(
        "/categories", headers=user1_headers, json={"name": "Категория user1"}
    )
    assert created_category.status_code == 201, created_category.text
    category_id = created_category.json()["id"]

    response = client.post(
        "/tasks", headers=user2_headers, json=_task_payload(category_id=category_id)
    )

    assert response.status_code == 404
    assert response.json()["error_code"] == "NOT_FOUND"


def test_foreign_admin_endpoints_require_role(client):
    # user2 (user) → GET /admin/users → 403 (require_role, работа №13)
    _, user2_headers = _register_and_token(client, "user11@example.com")

    response = client.get("/admin/users", headers=user2_headers)

    assert response.status_code == 403
    assert "Requires role admin or higher" in response.json()["detail"]
