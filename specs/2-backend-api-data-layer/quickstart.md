# Quickstart Guide: Backend API & Data Layer for Todo Web App

## Prerequisites

Before starting the backend API implementation, ensure you have:

- Python 3.11+ installed
- Access to Neon PostgreSQL database
- Completed the authentication & user identity management feature
- Understanding of JWT-based authentication

## 1. Project Setup

### 1.1 Environment Variables

Create a `.env` file in the backend directory:

```bash
DATABASE_URL=your-neon-postgres-connection-string
JWT_SECRET=your-32-characters-or-longer-jwt-secret
DEBUG=true
```

> ⚠️ **Security Warning**: In production, use a strong, randomly generated JWT_SECRET that is at least 32 characters long.

### 1.2 Backend Dependencies

From your backend directory, install required packages:

```bash
pip install fastapi uvicorn sqlmodel psycopg2-binary python-jose[cryptography] python-multipart python-dotenv pydantic[email] pytest httpx
```

## 2. Implementation Steps

### 2.1 Database Models

Create the data models as defined in the data model document:

**File: `backend/src/models/task.py`**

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
```

### 2.2 Database Session Management

Create database session management:

**File: `backend/src/database/session.py`**

```python
from sqlmodel import create_engine, Session
from contextlib import contextmanager
import os

# Get database URL from environment
DATABASE_URL = os.getenv("DATABASE_URL")

# Create the database engine
engine = create_engine(DATABASE_URL, echo=(os.getenv("DEBUG", "false").lower() == "true"))

@contextmanager
def get_session():
    """Context manager for database sessions"""
    with Session(engine) as session:
        yield session
```

### 2.3 Authentication Dependency

Use the JWT validation from the authentication feature:

**File: `backend/src/api/deps.py`**

```python
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer
from src.auth.jwt_handler import get_current_user_from_token
from typing import Dict, Any

security = HTTPBearer()

def get_current_user(credentials=Depends(security)) -> Dict[str, Any]:
    """
    Dependency to get the current authenticated user from JWT
    """
    token = credentials.credentials

    user_data = get_current_user_from_token(token)

    if user_data is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user_data
```

### 2.4 Task API Endpoints

Create the main task API endpoints:

**File: `backend/src/api/tasks.py`**

```python
from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from uuid import UUID
from src.models.task import Task, TaskBase
from src.api.deps import get_current_user
from src.database.session import get_session
from contextlib import contextmanager
from sqlmodel import select, Session

router = APIRouter(prefix="/tasks", tags=["tasks"])

@router.post("/", response_model=Task, status_code=status.HTTP_201_CREATED)
def create_task(
    task_base: TaskBase,
    current_user=Depends(get_current_user)
):
    """
    Create a new task for the authenticated user
    """
    with get_session() as session:
        # Create task with authenticated user ID
        task = Task(
            title=task_base.title,
            description=task_base.description,
            completed=task_base.completed,
            user_id=UUID(current_user["user_id"])  # Get user ID from JWT
        )

        session.add(task)
        session.commit()
        session.refresh(task)

        return task

@router.get("/", response_model=List[Task])
def get_tasks(
    current_user=Depends(get_current_user)
):
    """
    Get all tasks for the authenticated user
    """
    with get_session() as session:
        user_id = UUID(current_user["user_id"])
        tasks = session.exec(select(Task).where(Task.user_id == user_id)).all()
        return tasks

@router.get("/{task_id}", response_model=Task)
def get_task(
    task_id: UUID,
    current_user=Depends(get_current_user)
):
    """
    Get a specific task for the authenticated user
    """
    with get_session() as session:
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

@router.put("/{task_id}", response_model=Task)
def update_task(
    task_id: UUID,
    task_update: TaskBase,
    current_user=Depends(get_current_user)
):
    """
    Update a specific task for the authenticated user
    """
    with get_session() as session:
        user_id = UUID(current_user["user_id"])
        task = session.exec(
            select(Task).where(Task.id == task_id).where(Task.user_id == user_id)
        ).first()

        if not task:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Task not found"
            )

        # Update task fields
        task.title = task_update.title
        task.description = task_update.description
        task.completed = task_update.completed

        session.add(task)
        session.commit()
        session.refresh(task)

        return task

@router.patch("/{task_id}/complete")
def toggle_task_completion(
    task_id: UUID,
    current_user=Depends(get_current_user)
):
    """
    Toggle the completion status of a task
    """
    with get_session() as session:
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
        session.add(task)
        session.commit()
        session.refresh(task)

        return {"id": task.id, "completed": task.completed, "updated_at": task.updated_at}

@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: UUID,
    current_user=Depends(get_current_user)
):
    """
    Delete a specific task for the authenticated user
    """
    with get_session() as session:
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
```

### 2.5 Register API Routes

Integrate the task API with your main application:

**File: `backend/src/main.py`**

```python
from fastapi import FastAPI
from src.api.tasks import router as tasks_router

app = FastAPI(title="Todo Web App API")

# Include task API routes
app.include_router(tasks_router, prefix="/api/v1", tags=["tasks"])

@app.get("/")
def read_root():
    return {"message": "Todo Web App API"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

## 3. Running the API

Start the development server:

```bash
cd backend
uvicorn src.main:app --reload
```

The API will be available at `http://localhost:8000`.

## 4. Testing the API

### 4.1 Testing with cURL

First, get a JWT token from your authentication endpoint. Then use it to make requests:

```bash
# Create a new task
curl -X POST http://localhost:8000/api/v1/tasks \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title": "Test task", "description": "A sample task"}'

# Get all user tasks
curl -X GET http://localhost:8000/api/v1/tasks \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"

# Toggle task completion
curl -X PATCH http://localhost:8000/api/v1/tasks/TASK_ID_HERE/complete \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

### 4.2 Running Tests

Create basic tests for your API endpoints:

```bash
# From the backend directory
python -m pytest src/tests/ -v
```

## 5. Security Best Practices

- Always validate JWT tokens for every endpoint that requires authentication
- Use user ID from JWT token, never from URL parameters
- Return 404 for unauthorized access attempts to prevent user enumeration
- Validate input data with Pydantic models
- Use HTTPS in production
- Keep JWT secrets secure and rotate them periodically
- Implement rate limiting for authentication endpoints