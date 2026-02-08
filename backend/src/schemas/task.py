from pydantic import BaseModel, ConfigDict
from typing import Optional
import uuid
from datetime import datetime

class TaskCreate(BaseModel):
    """
    Schema for creating a new task
    User ID is automatically set from authentication context
    """
    title: str
    description: Optional[str] = None


class TaskResponse(BaseModel):
    """
    Schema for returning task data to clients
    """
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    title: str
    description: Optional[str]
    completed: bool
    user_id: uuid.UUID  # Included for transparency, but client should not modify
    created_at: datetime
    updated_at: datetime


class TaskUpdate(BaseModel):
    """
    Schema for partially updating a task
    """
    title: Optional[str] = None
    description: Optional[str] = None
    completed: Optional[bool] = None


class TaskToggleResponse(BaseModel):
    """
    Schema for toggling task completion status
    """
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    completed: bool
    updated_at: datetime