from datetime import datetime
from typing import Optional
from sqlmodel import SQLModel


class TaskCreate(SQLModel):
    title: str
    description: Optional[str] = None
    priority: str = "medium"


class TaskUpdate(SQLModel):
    title: Optional[str] = None
    description: Optional[str] = None
    completed: Optional[bool] = None
    priority: Optional[str] = None


class TaskRead(SQLModel):
    id: int
    title: str
    description: Optional[str]
    completed: bool
    priority: str
    created_at: datetime


class AITaskAnalyzeRequest(SQLModel):
    goal: str


class AITaskAnalyzeResponse(SQLModel):
    goal: str
    suggested_priority: str
    estimated_minutes: int
    subtasks: list[str]
