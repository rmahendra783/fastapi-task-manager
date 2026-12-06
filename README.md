# AI-Powered Task & Workflow API (FastAPI + PostgreSQL + Local LLM)

![FastAPI CI](https://github.com/rmahendra783/fastapi-task-manager/actions/workflows/ci.yml/badge.svg)

A production-grade RESTful backend service built with **Python 3.12**, **FastAPI**, **SQLModel**, **PostgreSQL**, and **Alembic**, designed with modular MVC + Service Object architecture principles.

## Key Engineering Highlights

- **Modular MVC + Service Architecture:** Clean separation across `models/` (SQLModel ORM), `schemas/` (Pydantic v2 validation), `routers/` (REST endpoints), `core/` (JWT security), and `services/` (LLM inference).
- **JWT Authentication & Ownership:** Stateless Bearer token authentication (`PyJWT` + `Argon2` password hashing) using FastAPI Dependency Injection (`Depends(get_current_user)`) with strict user-level data scoping.
- **Relational Modeling & N+1 Optimization:** One-to-Many `Task -> Subtask` associations with `CASCADE` deletes and eager loading via SQLAlchemy `selectinload()` to eliminate N+1 queries.
- **Structured AI Task Generation:** Integrates local **Ollama (`llama3.2:1b`)** via the OpenAI-compatible SDK with Pydantic Structured Outputs to classify task priority, estimate effort, and persist actionable subtasks into PostgreSQL.
- **Transactional Test Suite & CI:** Isolated PostgreSQL test database with `Pytest` fixture transaction rollbacks, LLM monkeypatching, and automated **GitHub Actions CI**.

## Tech Stack

- **Framework:** FastAPI, Uvicorn, Pydantic v2
- **Database & ORM:** PostgreSQL 16, SQLModel, SQLAlchemy, Alembic
- **Security:** PyJWT, `pwdlib[argon2]`, OAuth2 Password Flow
- **AI / LLM:** Local Ollama (`llama3.2:1b`), OpenAI SDK Structured Outputs
- **Testing & DevOps:** Pytest, `uv`, Docker, Docker Compose, GitHub Actions

## Quick Start (Local Development)

1. Install dependencies: `uv sync`
2. Configure environment variables: `cp .env.example .env`
3. Run database migrations: `uv run alembic upgrade head`
4. Start development server: `uv run uvicorn app.main:app --reload`

Open interactive Swagger API docs at: `[http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)`

## Quick Start (Docker Compose)

Run `docker compose up --build`

## Running Tests

Run `uv run pytest -v`
