from datetime import datetime
from typing import List, Optional
from sqlmodel import SQLModel


class SubtaskRead(SQLModel):
    id: int
    title: str
    completed: bool
    task_id: int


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


class TaskReadWithSubtasks(TaskRead):
    subtasks: List[SubtaskRead] = []


class AITaskAnalyzeRequest(SQLModel):
    goal: str


class AITaskAnalyzeResponse(SQLModel):
    goal: str
    suggested_priority: str
    estimated_minutes: int
    subtasks: List[str]
