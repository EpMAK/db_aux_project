"""Integration tests for auth, task CRUD, filters and analytics."""


def test_register_and_login_success(client):
    register = client.post(
        "/auth/register",
        json={"username": "alice", "full_name": "Alice", "password": "secret123"},
    )
    assert register.status_code == 201

    login = client.post(
        "/auth/token",
        data={"username": "alice", "password": "secret123"},
        headers={"content-type": "application/x-www-form-urlencoded"},
    )
    assert login.status_code == 200
    assert "access_token" in login.json()


def test_register_duplicate_user_returns_400(client):
    payload = {"username": "alice", "full_name": "Alice", "password": "secret123"}
    first = client.post("/auth/register", json=payload)
    second = client.post("/auth/register", json=payload)

    assert first.status_code == 201
    assert second.status_code == 400


def test_login_invalid_credentials_returns_401(client):
    client.post(
        "/auth/register",
        json={"username": "alice", "full_name": "Alice", "password": "secret123"},
    )
    response = client.post(
        "/auth/token",
        data={"username": "alice", "password": "wrong-pass"},
        headers={"content-type": "application/x-www-form-urlencoded"},
    )
    assert response.status_code == 401


def test_unauthorized_requests_are_rejected(client):
    tasks = client.get("/tasks")
    analytics = client.get("/analytics/summary")

    assert tasks.status_code == 401
    assert analytics.status_code == 401


def test_task_crud_and_filters(client, auth_headers, second_user_id):
    created = client.post(
        "/tasks",
        json={"title": "Task 1", "description": "Desc", "topic": "backend", "assigned_to": second_user_id},
        headers=auth_headers,
    )
    assert created.status_code == 201
    task_id = created.json()["id"]

    client.patch(f"/tasks/{task_id}/status", json={"status": "in_progress"}, headers=auth_headers)

    by_topic = client.get("/tasks?topic=backend", headers=auth_headers)
    by_status = client.get("/tasks?status=in_progress", headers=auth_headers)
    by_assignee = client.get(f"/tasks?assignee_id={second_user_id}", headers=auth_headers)

    assert by_topic.status_code == 200 and len(by_topic.json()) == 1
    assert by_status.status_code == 200 and len(by_status.json()) == 1
    assert by_assignee.status_code == 200 and len(by_assignee.json()) == 1

    fetched = client.get(f"/tasks/{task_id}", headers=auth_headers)
    assert fetched.status_code == 200

    updated = client.put(
        f"/tasks/{task_id}",
        json={"title": "Task 1 updated", "description": "Updated"},
        headers=auth_headers,
    )
    assert updated.status_code == 200
    assert updated.json()["title"] == "Task 1 updated"

    remove = client.delete(f"/tasks/{task_id}", headers=auth_headers)
    assert remove.status_code == 204


def test_task_errors_for_missing_entities(client, auth_headers):
    create_invalid_assignee = client.post(
        "/tasks",
        json={"title": "Task", "topic": "backend", "assigned_to": 9999},
        headers=auth_headers,
    )
    assert create_invalid_assignee.status_code == 404

    get_missing = client.get("/tasks/9999", headers=auth_headers)
    update_missing = client.put("/tasks/9999", json={"title": "x"}, headers=auth_headers)
    patch_missing = client.patch("/tasks/9999/status", json={"status": "done"}, headers=auth_headers)
    delete_missing = client.delete("/tasks/9999", headers=auth_headers)

    assert get_missing.status_code == 404
    assert update_missing.status_code == 404
    assert patch_missing.status_code == 404
    assert delete_missing.status_code == 404


def test_analytics_endpoints(client, auth_headers, second_user_id):
    client.post(
        "/tasks",
        json={"title": "Task A", "topic": "db", "assigned_to": second_user_id},
        headers=auth_headers,
    )
    client.post(
        "/tasks",
        json={"title": "Task B", "topic": "db", "assigned_to": second_user_id},
        headers=auth_headers,
    )

    summary = client.get("/analytics/summary", headers=auth_headers)
    assert summary.status_code == 200
    body = summary.json()
    assert body["total"] == 2
    assert any(item["key"] == "db" for item in body["by_topic"])

    chart = client.get("/analytics/status-chart", headers=auth_headers)
    assert chart.status_code == 200
    assert chart.headers["content-type"] == "image/png"


def test_sql_injection_like_payloads_do_not_bypass_auth(client):
    client.post(
        "/auth/register",
        json={"username": "safe_user", "full_name": "Safe User", "password": "secret123"},
    )

    injection_login = client.post(
        "/auth/token",
        data={"username": "' OR 1=1 --", "password": "anything"},
        headers={"content-type": "application/x-www-form-urlencoded"},
    )
    assert injection_login.status_code == 401
