from app.schemas.task import AITaskAnalyzeResponse


def test_register_and_login_flow(client):
    reg_res = client.post(
        "/auth/register",
        json={"email": "newdev@example.com", "password": "Password123!"},
    )
    assert reg_res.status_code == 201
    assert reg_res.json()["email"] == "newdev@example.com"

    login_res = client.post(
        "/auth/login",
        data={"username": "newdev@example.com", "password": "Password123!"},
    )
    assert login_res.status_code == 200
    body = login_res.json()
    assert "access_token" in body
    assert body["token_type"] == "bearer"


def test_unauthenticated_access_returns_401(client):
    response = client.get("/tasks/")
    assert response.status_code == 401


def test_create_task(auth_client):
    response = auth_client.post(
        "/tasks/",
        json={"title": "Authenticated Postgres Task", "priority": "high"},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Authenticated Postgres Task"
    assert data["priority"] == "high"
    assert data["completed"] is False


def test_read_tasks(auth_client):
    auth_client.post("/tasks/", json={"title": "Task Alpha"})
    auth_client.post("/tasks/", json={"title": "Task Beta"})

    response = auth_client.get("/tasks/")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2


def test_update_and_delete_task(auth_client):
    create_res = auth_client.post("/tasks/", json={"title": "Initial Title"})
    task_id = create_res.json()["id"]

    update_res = auth_client.patch(
        f"/tasks/{task_id}",
        json={"title": "Updated Title", "completed": True},
    )
    assert update_res.status_code == 200
    assert update_res.json()["completed"] is True

    delete_res = auth_client.delete(f"/tasks/{task_id}")
    assert delete_res.status_code == 204

    get_res = auth_client.get(f"/tasks/{task_id}")
    assert get_res.status_code == 404


def test_user_cannot_access_another_users_task(auth_client, client):
    # Create task as primary user (mahendra@example.com)
    res = auth_client.post("/tasks/", json={"title": "Private Task"})
    task_id = res.json()["id"]

    # Register & login as second user
    client.post(
        "/auth/register",
        json={"email": "other@example.com", "password": "Password123!"},
    )
    login = client.post(
        "/auth/login",
        data={"username": "other@example.com", "password": "Password123!"},
    )
    other_token = login.json()["access_token"]

    # Attempt to read primary user's task with second user's token
    forbidden_res = client.get(
        f"/tasks/{task_id}",
        headers={"Authorization": f"Bearer {other_token}"},
    )
    assert forbidden_res.status_code == 404


def test_generate_and_save_task_with_subtasks(auth_client, monkeypatch):
    def mock_analyze(goal: str) -> AITaskAnalyzeResponse:
        return AITaskAnalyzeResponse(
            goal=goal,
            suggested_priority="high",
            estimated_minutes=60,
            subtasks=[
                "Design relational schema",
                "Run Alembic migration",
                "Verify eager loading with selectinload",
            ],
        )

    monkeypatch.setattr("app.routers.tasks.analyze_task_with_ai", mock_analyze)

    response = auth_client.post(
        "/tasks/generate",
        json={"goal": "Implement JWT Auth & Task Ownership"},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["priority"] == "high"
    assert len(data["subtasks"]) == 3


def test_filter_search_and_pagination(auth_client):
    auth_client.post("/tasks/", json={"title": "Docker Setup", "priority": "high"})
    auth_client.post("/tasks/", json={"title": "Write Pytest", "priority": "medium"})
    auth_client.post("/tasks/", json={"title": "Docker Compose CI", "priority": "high"})

    # Filter by priority & search
    res = auth_client.get("/tasks/?priority=high&search=docker")
    assert res.status_code == 200
    data = res.json()
    assert len(data) == 2

    # Pagination limit
    page_res = auth_client.get("/tasks/?limit=1&offset=0")
    assert page_res.status_code == 200
    assert len(page_res.json()) == 1


def test_subtask_toggle_and_progress_percentage(auth_client, monkeypatch):
    def mock_analyze(goal: str) -> AITaskAnalyzeResponse:
        return AITaskAnalyzeResponse(
            goal=goal,
            suggested_priority="high",
            estimated_minutes=30,
            subtasks=["Step 1", "Step 2"],
        )

    monkeypatch.setattr("app.routers.tasks.analyze_task_with_ai", mock_analyze)

    create_res = auth_client.post("/tasks/generate", json={"goal": "Progress Test"})
    task = create_res.json()
    assert task["progress_percentage"] == 0.0

    # Complete first subtask -> 50% progress
    sub1_id = task["subtasks"][0]["id"]
    sub2_id = task["subtasks"][1]["id"]
    auth_client.patch(f"/tasks/{task['id']}/subtasks/{sub1_id}", json={"completed": True})

    mid_res = auth_client.get(f"/tasks/{task['id']}").json()
    assert mid_res["progress_percentage"] == 50.0
    assert mid_res["completed"] is False

    # Complete second subtask -> 100% progress & parent auto-completed
    auth_client.patch(f"/tasks/{task['id']}/subtasks/{sub2_id}", json={"completed": True})
    final_res = auth_client.get(f"/tasks/{task['id']}").json()
    assert final_res["progress_percentage"] == 100.0
    assert final_res["completed"] is True
