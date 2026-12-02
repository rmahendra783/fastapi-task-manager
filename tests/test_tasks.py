def test_create_task(client):
    response = client.post(
        "/tasks/",
        json={"title": "Production Postgres Test", "description": "Verify real DB constraints"},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Production Postgres Test"
    assert data["completed"] is False
    assert "id" in data
    assert "created_at" in data


def test_create_task_validation_error(client):
    # Empty payload should trigger Pydantic 422 Unprocessable Entity
    response = client.post("/tasks/", json={})
    assert response.status_code == 422


def test_read_tasks(client):
    client.post("/tasks/", json={"title": "Task Alpha"})
    client.post("/tasks/", json={"title": "Task Beta"})

    response = client.get("/tasks/")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    assert data[0]["title"] == "Task Alpha"


def test_read_nonexistent_task_returns_404(client):
    response = client.get("/tasks/999999")
    assert response.status_code == 404


def test_update_task(client):
    create_res = client.post("/tasks/", json={"title": "Initial Title"})
    task_id = create_res.json()["id"]

    update_res = client.patch(
        f"/tasks/{task_id}",
        json={"title": "Updated Title", "completed": True},
    )
    assert update_res.status_code == 200
    assert update_res.json()["title"] == "Updated Title"
    assert update_res.json()["completed"] is True


def test_delete_task(client):
    create_res = client.post("/tasks/", json={"title": "Delete Me"})
    task_id = create_res.json()["id"]

    delete_res = client.delete(f"/tasks/{task_id}")
    assert delete_res.status_code == 204

    get_res = client.get(f"/tasks/{task_id}")
    assert get_res.status_code == 404


def test_analyze_task_with_ai(client, monkeypatch):
    from app.schemas.task import AITaskAnalyzeResponse

    def mock_analyze(goal: str) -> AITaskAnalyzeResponse:
        return AITaskAnalyzeResponse(
            goal=goal,
            suggested_priority="high",
            estimated_minutes=45,
            subtasks=[
                "Backup production PostgreSQL database",
                "Run Alembic migration on staging",
                "Verify zero-downtime deployment",
            ],
        )

    monkeypatch.setattr("app.routers.tasks.analyze_task_with_ai", mock_analyze)

    response = client.post(
        "/tasks/analyze",
        json={"goal": "Zero-downtime PostgreSQL schema migration"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["suggested_priority"] == "high"
    assert data["estimated_minutes"] == 45
    assert len(data["subtasks"]) == 3


def test_generate_and_save_task_with_subtasks(client, monkeypatch):
    from app.schemas.task import AITaskAnalyzeResponse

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

    response = client.post(
        "/tasks/generate",
        json={"goal": "Implement One-to-Many Task Subtasks"},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Implement One-to-Many Task Subtasks"
    assert data["priority"] == "high"
    assert len(data["subtasks"]) == 3
    assert data["subtasks"][0]["title"] == "Design relational schema"
