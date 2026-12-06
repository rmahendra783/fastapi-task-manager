from contextlib import asynccontextmanager
from fastapi import FastAPI

from app.database import init_db
from app.models import task, user  # noqa: F401 - ensures table metadata registration
from app.routers import auth, tasks


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="Task Management API",
    description="Modular FastAPI + PostgreSQL service with JWT Auth & AI Task Generation",
    version="0.2.0",
    lifespan=lifespan,
)


@app.get("/health", tags=["System"])
def health_check():
    return {"status": "ok"}


app.include_router(auth.router)
app.include_router(tasks.router)
