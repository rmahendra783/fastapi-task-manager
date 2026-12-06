from datetime import datetime
from typing import List, Optional
from pydantic import computed_field
from sqlmodel import SQLModel


class SubtaskRead(SQLModel):
    id: int
    title: str
    completed: bool
    task_id: int


class SubtaskUpdate(SQLModel):
    title: Optional[str] = None
    completed: Optional[bool] = None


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

    @computed_field
    @property
    def progress_percentage(self) -> float:
        if not self.subtasks:
            return 100.0 if self.completed else 0.0
        done = sum(1 for s in self.subtasks if s.completed)
        return round((done / len(self.subtasks)) * 100, 1)


class AITaskAnalyzeRequest(SQLModel):
    goal: str


class AITaskAnalyzeResponse(SQLModel):
    goal: str
    suggested_priority: str
    estimated_minutes: int
    subtasks: List[str]
