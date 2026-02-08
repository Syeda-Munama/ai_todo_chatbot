from sqlmodel import SQLModel, Field
from typing import Optional
import uuid
from datetime import datetime
from pydantic import BaseModel, EmailStr, ConfigDict

class User(SQLModel, table=True):
    """
    User model representing an authenticated user in the system
    """
    id: Optional[uuid.UUID] = Field(default=None, primary_key=True)
    email: Optional[str] = Field(unique=True, index=True, nullable=False)
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    created_at: Optional[datetime] = Field(default=None)
    updated_at: Optional[datetime] = Field(default=None)
    is_active: Optional[bool] = Field(default=None)
    email_verified: Optional[bool] = Field(default=None)
    hashed_password: Optional[str] = Field(default=None)  # For authentication

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    first_name: Optional[str] = None
    last_name: Optional[str] = None

class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    email: str
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    is_active: bool = True
    email_verified: bool = False
    created_at: datetime
    updated_at: datetime