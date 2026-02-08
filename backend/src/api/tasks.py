from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from uuid import UUID, uuid4
from sqlmodel import select, Session
from src.models.task import Task, TaskBase
from src.schemas.task import TaskCreate, TaskResponse, TaskUpdate, TaskToggleResponse
from src.api.deps import get_current_user
from src.database.session import get_session
from datetime import datetime

router = APIRouter(prefix="/tasks", tags=["tasks"])

@router.post("/", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
def create_task(
    task_create: TaskCreate,
    current_user=Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Create a new task for the authenticated user
    """
    # Create task with authenticated user ID and timestamps
    current_time = datetime.utcnow()
    task = Task(
        id=uuid4(),
        title=task_create.title,
        description=task_create.description,
        completed=False,  # Default to not completed
        user_id=UUID(current_user["user_id"]),  # Get user ID from JWT
        created_at=current_time,
        updated_at=current_time
    )

    session.add(task)
    session.commit()
    session.refresh(task)

    return task


@router.get("/", response_model=List[TaskResponse])
def get_tasks(
    current_user=Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Get all tasks for the authenticated user
    """
    user_id = UUID(current_user["user_id"])
    tasks = session.exec(select(Task).where(Task.user_id == user_id)).all()
    return tasks


@router.get("/{task_id}", response_model=TaskResponse)
def get_task(
    task_id: UUID,
    current_user=Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Get a specific task for the authenticated user
    NOTE: User validation happens within the query by filtering by user_id from JWT
    """
    user_id = UUID(current_user["user_id"])
    task = session.exec(
        select(Task).where(Task.id == task_id).where(Task.user_id == user_id)
    ).first()

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    return task


@router.put("/{task_id}", response_model=TaskResponse)
def update_task(
    task_id: UUID,
    task_update: TaskUpdate,
    current_user=Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Update a specific task for the authenticated user
    """
    user_id = UUID(current_user["user_id"])
    task = session.exec(
        select(Task).where(Task.id == task_id).where(Task.user_id == user_id)
    ).first()

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    # Update task fields if provided
    if task_update.title is not None:
        task.title = task_update.title
    if task_update.description is not None:
        task.description = task_update.description
    if task_update.completed is not None:
        task.completed = task_update.completed

    task.updated_at = datetime.utcnow()

    session.add(task)
    session.commit()
    session.refresh(task)

    return task


@router.patch("/{task_id}/complete", response_model=TaskToggleResponse)
def toggle_task_completion(
    task_id: UUID,
    current_user=Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Toggle the completion status of a task
    """
    user_id = UUID(current_user["user_id"])
    task = session.exec(
        select(Task).where(Task.id == task_id).where(Task.user_id == user_id)
    ).first()

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    # Toggle completion status
    task.completed = not task.completed
    task.updated_at = datetime.utcnow()

    session.add(task)
    session.commit()
    session.refresh(task)

    return TaskToggleResponse(
        id=task.id,
        completed=task.completed,
        updated_at=task.updated_at
    )


@router.patch("/{task_id}", response_model=TaskResponse)
def partial_update_task(
    task_id: UUID,
    task_update: TaskUpdate,
    current_user=Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Partially update a specific task for the authenticated user
    """
    user_id = UUID(current_user["user_id"])
    task = session.exec(
        select(Task).where(Task.id == task_id).where(Task.user_id == user_id)
    ).first()

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    # Update task fields if provided
    if task_update.title is not None:
        task.title = task_update.title
    if task_update.description is not None:
        task.description = task_update.description
    if task_update.completed is not None:
        task.completed = task_update.completed

    task.updated_at = datetime.utcnow()

    session.add(task)
    session.commit()
    session.refresh(task)

    return task


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: UUID,
    current_user=Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Delete a specific task for the authenticated user
    """
    user_id = UUID(current_user["user_id"])
    task = session.exec(
        select(Task).where(Task.id == task_id).where(Task.user_id == user_id)
    ).first()

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    session.delete(task)
    session.commit()

    # Return 204 No Content
    return