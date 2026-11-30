from datetime import datetime
from typing import Optional
from sqlmodel import SQLModel


class TaskCreate(SQLModel):
    title: str
    description: Optional[str] = None


class TaskUpdate(SQLModel):
    title: Optional[str] = None
    description: Optional[str] = None
    completed: Optional[bool] = None


class TaskRead(SQLModel):
    id: int
    title: str
    description: Optional[str]
    completed: bool
    created_at: datetime
