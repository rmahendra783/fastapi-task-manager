from datetime import datetime, timezone
from typing import Optional
from sqlmodel import Field, SQLModel


class Task(SQLModel, table=True):
    __tablename__ = "tasks"

    id: Optional[int] = Field(default=None, primary_key=True)
    title: str = Field(index=True, max_length=255)
    description: Optional[str] = Field(default=None)
    completed: bool = Field(default=False)
    priority: str = Field(
        default="medium",
        max_length=20,
        sa_column_kwargs={"server_default": "medium"},
    )
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
