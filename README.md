# AI-Powered Task & Workflow API (FastAPI + PostgreSQL + Local LLM)

![FastAPI CI](https://github.com/rmahendra783/fastapi-task-manager/actions/workflows/ci.yml/badge.svg)

A production-grade RESTful backend service built with **Python 3.12**, **FastAPI**, **SQLModel**, **PostgreSQL**, and **Alembic**, designed with modular MVC + Service Object architecture principles.

## Key Engineering Highlights

- **Modular MVC + Service Architecture:** Clean separation across `models/` (SQLModel ORM), `schemas/` (Pydantic v2 validation), `routers/` (REST endpoints), `core/` (JWT security), and `services/` (LLM inference).
- **JWT Authentication & Ownership:** Stateless Bearer token authentication (`PyJWT` + `Argon2` password hashing) using FastAPI Dependency Injection (`Depends(get_current_user)`) with strict user-level data scoping.
- **Relational Modeling & N+1 Optimization:** One-to-Many `Task -> Subtask` associations with `CASCADE` deletes and eager loading via SQLAlchemy `selectinload()` to eliminate N+1 queries.
- **Dynamic Filtering, Search & Pagination:** Supports query-based filtering (`priority`, `completed`), case-insensitive `ilike` title search (`search`), and offset-based pagination (`limit`, `offset`) on `GET /tasks/`.
- **Subtask Workflows & Computed Progress:** Nested subtask toggling (`PATCH /tasks/{task_id}/subtasks/{subtask_id}`) with automatic parent task completion sync and dynamic Pydantic `@computed_field` (`progress_percentage`) calculation.
- **Structured AI Task Generation:** Integrates local **Ollama (`llama3.2:1b`)** via the OpenAI-compatible SDK with Pydantic Structured Outputs to classify task priority, estimate effort, and persist actionable subtasks into PostgreSQL.
- **Transactional Test Suite & CI:** Isolated PostgreSQL test database with `Pytest` fixture transaction rollbacks, LLM monkeypatching, and automated **GitHub Actions CI**.

## Tech Stack

- **Framework:** FastAPI, Uvicorn, Pydantic v2
- **Database & ORM:** PostgreSQL 16, SQLModel, SQLAlchemy, Alembic
- **Security:** PyJWT, `pwdlib[argon2]`, OAuth2 Password Flow
- **AI / LLM:** Local Ollama (`llama3.2:1b`), OpenAI SDK Structured Outputs
- **Testing & DevOps:** Pytest, `uv`, Docker, Docker Compose, GitHub Actions

## API Endpoints Overview

| Method | Endpoint | Auth | Description |
| :--- | :--- | :---: | :--- |
| `GET` | `/health` | No | Service health check probe |
| `POST` | `/auth/register` | No | Register a new user with Argon2 password hashing |
| `POST` | `/auth/login` | No | Authenticate user and issue JWT Bearer token |
| `POST` | `/tasks/` | Yes | Create a new task scoped to the authenticated user |
| `GET` | `/tasks/` | Yes | List user tasks with `priority`, `completed`, `search`, `limit`, and `offset` filters |
| `GET` | `/tasks/{task_id}` | Yes | Retrieve a task, its subtasks, and computed `progress_percentage` |
| `PATCH` | `/tasks/{task_id}` | Yes | Partially update task attributes |
| `PATCH` | `/tasks/{task_id}/subtasks/{subtask_id}` | Yes | Toggle subtask status and auto-sync parent task completion |
| `DELETE` | `/tasks/{task_id}` | Yes | Delete a task and cascade-delete its subtasks |
| `POST` | `/tasks/analyze` | Yes | Preview AI-generated priority, effort estimate, and subtasks via Ollama |
| `POST` | `/tasks/generate` | Yes | Generate and persist a task with AI-broken-down subtasks in PostgreSQL |

## Quick Start (Local Development)

1. Install dependencies: `uv sync`
2. Configure environment variables: `cp .env.example .env`
3. Run database migrations: `uv run alembic upgrade head`
4. Start development server: `uv run uvicorn app.main:app --reload`

Open interactive Swagger API docs at: `http://127.0.0.1:8000/docs`

## Quick Start (Docker Compose)

Run `docker compose up --build`

## Running Tests

Run `uv run pytest -v`
