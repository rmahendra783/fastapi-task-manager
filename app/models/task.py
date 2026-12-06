from datetime import datetime, timezone
from typing import TYPE_CHECKING, List, Optional
from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from app.models.user import User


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

    # Rails equivalent: belongs_to :user
    user_id: int = Field(foreign_key="users.id", ondelete="CASCADE")
    owner: Optional["User"] = Relationship(back_populates="tasks")

    # Rails equivalent: has_many :subtasks, dependent: :destroy
    subtasks: List["Subtask"] = Relationship(
        back_populates="task",
        cascade_delete=True,
    )


class Subtask(SQLModel, table=True):
    __tablename__ = "subtasks"

    id: Optional[int] = Field(default=None, primary_key=True)
    title: str = Field(max_length=255)
    completed: bool = Field(default=False)
    task_id: int = Field(foreign_key="tasks.id", ondelete="CASCADE")

    # Rails equivalent: belongs_to :task
    task: Optional[Task] = Relationship(back_populates="subtasks")
