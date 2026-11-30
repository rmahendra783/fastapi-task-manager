# FastAPI + PostgreSQL Task API

A modular REST API built with FastAPI, SQLModel, and PostgreSQL, structured around clean separation of concerns (`models`, `schemas`, `routers`, `services`).

## Local Setup

1. Install dependencies:
   `uv sync`
2. Configure environment variables:
   `cp .env.example .env`
3. Start the development server:
   `uv run uvicorn app.main:app --reload`
4. Open interactive API documentation at `[http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)`.
