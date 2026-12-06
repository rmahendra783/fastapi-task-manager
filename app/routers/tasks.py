from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import selectinload
from sqlmodel import Session, select

from app.core.security import get_current_user
from app.database import get_session
from app.models.task import Subtask, Task
from app.models.user import User
from app.schemas.task import (
    AITaskAnalyzeRequest,
    AITaskAnalyzeResponse,
    SubtaskRead,
    SubtaskUpdate,
    TaskCreate,
    TaskRead,
    TaskReadWithSubtasks,
    TaskUpdate,
)
from app.services.ai_service import analyze_task_with_ai

router = APIRouter(prefix="/tasks", tags=["Tasks"])


@router.post("/", response_model=TaskRead, status_code=status.HTTP_201_CREATED)
def create_task(
    payload: TaskCreate,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    task = Task(**payload.model_dump(), user_id=current_user.id)
    session.add(task)
    session.commit()
    session.refresh(task)
    return task


@router.get("/", response_model=List[TaskReadWithSubtasks])
def list_tasks(
    priority: Optional[str] = Query(default=None, description="Filter by priority: low, medium, high"),
    completed: Optional[bool] = Query(default=None, description="Filter by completion status"),
    search: Optional[str] = Query(default=None, min_length=1, description="Case-insensitive title search"),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    statement = (
        select(Task)
        .where(Task.user_id == current_user.id)
        .options(selectinload(Task.subtasks))
    )

    if priority is not None:
        statement = statement.where(Task.priority == priority.lower())
    if completed is not None:
        statement = statement.where(Task.completed == completed)
    if search is not None:
        statement = statement.where(Task.title.ilike(f"%{search}%"))

    statement = statement.order_by(Task.id.desc()).offset(offset).limit(limit)
    return session.exec(statement).all()


@router.post("/analyze", response_model=AITaskAnalyzeResponse)
def analyze_task(
    payload: AITaskAnalyzeRequest,
    current_user: User = Depends(get_current_user),
):
    try:
        return analyze_task_with_ai(payload.goal)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Local AI service unavailable: {str(exc)}",
        )


@router.post(
    "/generate",
    response_model=TaskReadWithSubtasks,
    status_code=status.HTTP_201_CREATED,
)
def generate_and_save_task(
    payload: AITaskAnalyzeRequest,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    try:
        ai_plan = analyze_task_with_ai(payload.goal)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Local AI service unavailable: {str(exc)}",
        )

    priority = ai_plan.suggested_priority.lower()
    if priority not in {"low", "medium", "high"}:
        priority = "medium"

    task = Task(
        title=payload.goal,
        description=f"AI estimated effort: {ai_plan.estimated_minutes} mins",
        priority=priority,
        user_id=current_user.id,
        subtasks=[Subtask(title=step) for step in ai_plan.subtasks],
    )
    session.add(task)
    session.commit()

    statement = (
        select(Task)
        .where(Task.id == task.id)
        .options(selectinload(Task.subtasks))
    )
    return session.exec(statement).one()


@router.get("/{task_id}", response_model=TaskReadWithSubtasks)
def get_task(
    task_id: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    statement = (
        select(Task)
        .where(Task.id == task_id, Task.user_id == current_user.id)
        .options(selectinload(Task.subtasks))
    )
    task = session.exec(statement).first()
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Task not found"
        )
    return task


@router.patch("/{task_id}", response_model=TaskRead)
def update_task(
    task_id: int,
    payload: TaskUpdate,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    task = session.exec(
        select(Task).where(Task.id == task_id, Task.user_id == current_user.id)
    ).first()
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Task not found"
        )

    update_data = payload.model_dump(exclude_unset=True)
    task.sqlmodel_update(update_data)

    session.add(task)
    session.commit()
    session.refresh(task)
    return task


@router.patch("/{task_id}/subtasks/{subtask_id}", response_model=SubtaskRead)
def update_subtask(
    task_id: int,
    subtask_id: int,
    payload: SubtaskUpdate,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    # Verify task ownership first
    task = session.exec(
        select(Task)
        .where(Task.id == task_id, Task.user_id == current_user.id)
        .options(selectinload(Task.subtasks))
    ).first()
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Task not found"
        )

    subtask = next((s for s in task.subtasks if s.id == subtask_id), None)
    if not subtask:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Subtask not found"
        )

    update_data = payload.model_dump(exclude_unset=True)
    subtask.sqlmodel_update(update_data)
    session.add(subtask)

    # Auto-sync parent task completion if all subtasks are completed
    if task.subtasks:
        task.completed = all(s.completed for s in task.subtasks)
        session.add(task)

    session.commit()
    session.refresh(subtask)
    return subtask


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: int,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    task = session.exec(
        select(Task).where(Task.id == task_id, Task.user_id == current_user.id)
    ).first()
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Task not found"
        )
    session.delete(task)
    session.commit()
    return None
