# Data Model: Backend API & Data Layer for Todo Web App

## 1. Entity Models

### 1.1 User Model
```python
from sqlmodel import SQLModel, Field
from typing import Optional
import uuid
from datetime import datetime

class UserBase(SQLModel):
    email: str = Field(unique=True, index=True, nullable=False)
    first_name: Optional[str] = None
    last_name: Optional[str] = None

class User(UserBase, table=True):
    """
    User model representing an authenticated user in the system
    """
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    is_active: bool = Field(default=True)
    email_verified: bool = Field(default=False)

    # hashed_password is defined in the authentication layer
    # but referenced here for complete understanding
    # hashed_password: str = Field(nullable=False)
```

### 1.2 Task Model
```python
from sqlmodel import SQLModel, Field, Relationship
from typing import Optional
import uuid
from datetime import datetime

class TaskBase(SQLModel):
    title: str = Field(min_length=1, max_length=255, nullable=False)
    description: Optional[str] = Field(default=None, max_length=1000)
    completed: bool = Field(default=False)

class Task(TaskBase, table=True):
    """
    Task model representing a user's todo item with ownership
    """
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    user_id: uuid.UUID = Field(foreign_key="user.id", nullable=False, index=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationship to user (owner)
    # user: User = Relationship(back_populates="tasks")
```

### 1.3 Entity Relationships
- **User to Task**: One-to-many relationship (one user can have many tasks)
- **Task to User**: Many-to-one relationship (many tasks belong to one user)
- **Foreign Key**: Task.user_id references User.id with proper constraint
- **Indexing**: Task.user_id is indexed for efficient querying by user

## 2. Request/Response Schemas

### 2.1 Task Creation Schema
```python
from pydantic import BaseModel
from typing import Optional

class TaskCreate(BaseModel):
    """
    Schema for creating a new task
    User ID is automatically set from authentication context
    """
    title: str
    description: Optional[str] = None
```

### 2.2 Task Response Schema
```python
from pydantic import BaseModel
from typing import Optional
import uuid
from datetime import datetime

class TaskResponse(BaseModel):
    """
    Schema for returning task data to clients
    """
    id: uuid.UUID
    title: str
    description: Optional[str]
    completed: bool
    user_id: uuid.UUID  # Included for transparency, but client should not modify
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
```

### 2.3 Task Update Schema
```python
from pydantic import BaseModel
from typing import Optional

class TaskUpdate(BaseModel):
    """
    Schema for partially updating a task
    """
    title: Optional[str] = None
    description: Optional[str] = None
    completed: Optional[bool] = None
```

### 2.4 Task Toggle Completion Schema
```python
from pydantic import BaseModel

class TaskToggleResponse(BaseModel):
    """
    Schema for toggling task completion status
    """
    id: uuid.UUID
    completed: bool
    updated_at: datetime

    class Config:
        from_attributes = True
```

## 3. Database Schema

### 3.1 User Table
```sql
CREATE TABLE user (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE NOT NULL,
    first_name VARCHAR(50),
    last_name VARCHAR(50),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    is_active BOOLEAN DEFAULT TRUE,
    email_verified BOOLEAN DEFAULT FALSE
);

-- Index for email lookups
CREATE INDEX idx_user_email ON user(email);
```

### 3.2 Task Table
```sql
CREATE TABLE task (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    title VARCHAR(255) NOT NULL,
    description TEXT,
    completed BOOLEAN DEFAULT FALSE,
    user_id UUID NOT NULL REFERENCES user(id) ON DELETE CASCADE,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Index for user_id lookups (critical for user isolation)
CREATE INDEX idx_task_user_id ON task(user_id);

-- Composite index for common queries: user_id + completed status
CREATE INDEX idx_task_user_completed ON task(user_id, completed);
```

## 4. Validation Rules

### 4.1 Task Validation
- **Title**: Required, 1-255 characters
- **Description**: Optional, up to 1000 characters
- **Completed**: Boolean, defaults to False
- **Ownership**: Always assigned to authenticated user from JWT

### 4.2 User Validation
- **Email**: Required, unique, valid email format
- **First/Last Name**: Optional, up to 50 characters each
- **Active Status**: Boolean, defaults to True

## 5. State Transitions

### 5.1 Task States
- **Created**: Task exists with completed=False by default
- **Updated**: Task details can be modified by owner
- **Toggled**: completed status can be switched by owner
- **Deleted**: Task removed from system by owner

### 5.2 Task Completion Lifecycle
1. Task is created with completed=False
2. Owner can toggle completion status to True
3. Owner can toggle completion status back to False
4. Completion state changes update the updated_at timestamp

## 6. Indexing Strategy

### 6.1 Required Indexes
- **User email**: For authentication lookups
- **Task user_id**: Critical for user isolation queries
- **Task user_id + completed**: For common filtered queries

### 6.2 Performance Considerations
- Indexes on foreign keys for JOIN operations
- Composite indexes for common multi-field queries
- Consider query patterns when adding additional indexes
- Monitor performance and adjust indexes as needed

## 7. Security Constraints

### 7.1 Ownership Enforcement
- Every task query must filter by user_id
- User ID comes from authenticated JWT, not request parameters
- Cross-user access prevented at database and application levels

### 7.2 Data Integrity
- Foreign key constraints ensure referential integrity
- NOT NULL constraints on required fields
- CASCADE DELETE ensures cleanup when user is removed
- UUID primary keys prevent enumeration attacks