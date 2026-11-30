from contextlib import asynccontextmanager
from fastapi import FastAPI

from app.database import init_db
from app.models import task  # noqa: F401 - ensures table metadata registration
from app.routers import tasks


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="Task Management API",
    description="Modular FastAPI + PostgreSQL service built with MVC separation",
    version="0.1.0",
    lifespan=lifespan,
)


@app.get("/health", tags=["System"])
def health_check():
    return {"status": "ok"}


app.include_router(tasks.router)
