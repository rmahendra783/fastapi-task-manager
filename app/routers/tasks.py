from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import selectinload
from sqlmodel import Session, select

from app.core.security import get_current_user
from app.database import get_session
from app.models.task import Subtask, Task
from app.models.user import User
from app.schemas.task import (
    AITaskAnalyzeRequest,
    AITaskAnalyzeResponse,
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
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    statement = (
        select(Task)
        .where(Task.user_id == current_user.id)
        .options(selectinload(Task.subtasks))
    )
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
