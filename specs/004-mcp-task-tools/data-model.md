# Data Model: MCP Server & Task Tools

**Feature**: 004-mcp-task-tools
**Date**: 2026-02-08
**Status**: Final

## Entity Relationship Diagram

```
┌─────────────────┐
│     User        │
│─────────────────│
│ id (UUID) PK    │────┐
│ email           │    │
│ first_name      │    │
│ last_name       │    │ 1:N
│ created_at      │    │
│ updated_at      │    │
│ is_active       │    │
│ email_verified  │    │
│ hashed_password │    │
└─────────────────┘    │
                       │ owns
                       │
                       ▼
              ┌─────────────────┐
              │      Task       │
              │─────────────────│
              │ id (UUID) PK    │
              │ user_id (UUID) FK│───┐
              │ title           │   │
              │ description     │   │
              │ completed       │   │
              │ created_at      │   │
              │ updated_at      │   │
              └─────────────────┘   │
                                   │
                                   │ logged by
                                   │
                                   ▼
                         ┌─────────────────────┐
                         │ ToolInvocationLog   │
                         │─────────────────────│
                         │ id (UUID) PK        │
                         │ timestamp           │
                         │ user_id (UUID) FK   │
                         │ tool_name           │
                         │ parameters (JSON)   │
                         │ result (JSON)       │
                         │ error               │
                         │ execution_duration_ms│
                         └─────────────────────┘
```

## Entities

### User

**Purpose**: Represents an authenticated user in the system. Already exists from previous feature (auth-jwt-management).

**Attributes**:
- `id` (UUID, PK): Unique user identifier
- `email` (string, unique): User's email address
- `first_name` (string, optional): User's first name
- `last_name` (string, optional): User's last name
- `created_at` (datetime): Account creation timestamp
- `updated_at` (datetime): Last update timestamp
- `is_active` (boolean): Account status flag
- `email_verified` (boolean): Email verification status
- `hashed_password` (string): Bcrypt hash of user password

**Relationships**:
- One-to-Many with Task: One user can own multiple tasks

**SQLModel Definition** (existing):
```python
class User(SQLModel, table=True):
    id: Optional[uuid.UUID] = Field(default=None, primary_key=True)
    email: Optional[str] = Field(unique=True, index=True, nullable=False)
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    created_at: Optional[datetime] = Field(default=None)
    updated_at: Optional[datetime] = Field(default=None)
    is_active: Optional[bool] = Field(default=None)
    email_verified: Optional[bool] = Field(default=None)
    hashed_password: Optional[str] = Field(default=None)
```

**Validation Rules**:
- `email` must be unique and non-null
- `id` is auto-generated UUID
- `is_active` defaults to True
- `email_verified` defaults to False

---

### Task

**Purpose**: Represents a todo item owned by a user. Already exists from previous feature (backend-api-data-layer).

**Attributes**:
- `id` (UUID, PK): Unique task identifier
- `user_id` (UUID, FK): Owner of the task (references User.id)
- `title` (string, required): Task title (1-255 characters)
- `description` (string, optional): Detailed task description (max 1000 characters)
- `completed` (boolean): Task completion status (default: False)
- `created_at` (datetime): Task creation timestamp
- `updated_at` (datetime): Last modification timestamp

**Relationships**:
- Many-to-One with User: Multiple tasks belong to one user (via `user_id` foreign key)
- One-to-Many with ToolInvocationLog: Each task operation can have multiple log entries

**SQLModel Definition** (existing):
```python
class TaskBase(SQLModel):
    title: str = Field(min_length=1, max_length=255, nullable=False)
    description: Optional[str] = Field(default=None, max_length=1000)
    completed: bool = Field(default=False)

class Task(TaskBase, table=True):
    id: uuid.UUID = Field(default=None, primary_key=True)
    user_id: uuid.UUID = Field(foreign_key="user.id", nullable=False, index=True, ondelete="CASCADE")
    created_at: Optional[datetime] = Field(default=None)
    updated_at: Optional[datetime] = Field(default=None)
```

**Validation Rules**:
- `title` is required, min length 1, max length 255
- `description` is optional, max length 1000 if provided
- `completed` defaults to False
- `user_id` is required and must reference existing User (foreign key constraint)
- `user_id` has index for efficient querying
- Cascade delete: If user is deleted, all their tasks are deleted (`ondelete="CASCADE"`)

**State Transitions**:
```
[Not Completed] ←──→ [Completed]
     ↑                     ↓
     └───── toggle ────────┘
```

**Indexes**:
- Primary key: `id`
- Foreign key index: `user_id` (for efficient user-specific queries)

---

### ToolInvocationLog

**Purpose**: Audit trail for all MCP tool invocations. Enables traceability of agent behavior (Constitution Principle VII).

**Attributes**:
- `id` (UUID, PK): Unique log entry identifier
- `timestamp` (datetime): When the tool was invoked
- `user_id` (UUID, FK): User who invoked the tool (references User.id)
- `tool_name` (string): Name of the tool that was invoked (e.g., "add_task")
- `parameters` (JSON): Parameters passed to the tool
- `result` (JSON, optional): Return value from successful tool execution
- `error` (string, optional): Error message if tool execution failed
- `execution_duration_ms` (int, optional): Tool execution time in milliseconds

**Relationships**:
- Many-to-One with User: Multiple log entries belong to one user (via `user_id` foreign key)

**SQLModel Definition** (new):
```python
from typing import Optional, Dict, Any
from sqlmodel import SQLModel, Field, Column
from sqlalchemy import JSON
import uuid
from datetime import datetime

class ToolInvocationLog(SQLModel, table=True):
    """
    Audit trail for MCP tool invocations.
    Enables traceability of agent behavior per Constitution Principle VII.
    """
    id: Optional[uuid.UUID] = Field(default=None, primary_key=True)
    timestamp: datetime = Field(default=datetime.utcnow)
    user_id: uuid.UUID = Field(foreign_key="user.id", nullable=False, index=True)
    tool_name: str = Field(max_length=100, nullable=False, index=True)
    parameters: Dict[str, Any] = Field(sa_column=Column(JSON), default={})
    result: Optional[Dict[str, Any]] = Field(sa_column=Column(JSON), default=None)
    error: Optional[str] = Field(default=None)
    execution_duration_ms: Optional[int] = Field(default=None)
```

**Validation Rules**:
- `timestamp` defaults to current UTC time
- `user_id` is required and must reference existing User
- `tool_name` is required, max length 100
- `parameters` is required (can be empty dict `{}`)
- Either `result` or `error` should be populated (not both)
- `execution_duration_ms` is optional but should be populated for performance monitoring

**Indexes**:
- Primary key: `id`
- Foreign key index: `user_id` (for efficient user-specific audit queries)
- Tool name index: `tool_name` (for efficient tool-specific analytics)

**Data Retention** (out of scope for Phase 3):
- Future: Implement retention policy (e.g., keep logs for 90 days)
- Future: Archive old logs to cold storage

---

## Data Access Patterns

### User Isolation Enforcement

**All database queries MUST filter by user_id**:

```python
# ✅ CORRECT: Filters by user_id
tasks = session.exec(
    select(Task).where(Task.user_id == user_id)
).all()

# ❌ WRONG: No user filtering, violates security
tasks = session.exec(select(Task)).all()
```

### Ownership Validation Pattern

**For operations on specific tasks (get, update, delete)**:

```python
def get_task_with_ownership_validation(session: Session, task_id: UUID, user_id: UUID) -> Optional[Task]:
    """Get task only if it exists and belongs to user"""
    return session.exec(
        select(Task)
        .where(Task.id == task_id)
        .where(Task.user_id == user_id)  # Ownership validation
    ).first()
```

**If task not found, return 404 without revealing whether it's due to non-existence or ownership**:
- Security best practice: Don't leak information about which tasks exist in the system

### Session Management

**Stateless pattern: Create new session per tool invocation**:

```python
def add_tool(user_id: str, title: str, description: Optional[str]) -> dict:
    # Create new session for this invocation
    with Session(engine) as session:
        # Perform database operations
        task = Task(user_id=uuid.UUID(user_id), title=title, description=description)
        session.add(task)
        session.commit()
        session.refresh(task)

        # Return result
        return {"success": True, "task_id": str(task.id)}

    # Session automatically closed, no state retained
```

**Benefits**:
- No connection state leaks between invocations
- Automatic cleanup of database resources
- Thread-safe for concurrent tool invocations

### Transaction Management

**ACID compliance for task operations**:

```python
def update_task_tool(user_id: str, task_id: str, updates: dict) -> dict:
    with Session(engine) as session:
        try:
            # Multiple operations in single transaction
            task = get_task_with_ownership_validation(session, uuid.UUID(task_id), uuid.UUID(user_id))
            if not task:
                raise ValueError("Task not found")

            # Update fields
            for key, value in updates.items():
                setattr(task, key, value)
            task.updated_at = datetime.utcnow()

            # Commit all changes atomically
            session.add(task)
            session.commit()

            return {"success": True, "task": task_to_dict(task)}
        except Exception as e:
            # Rollback on error
            session.rollback()
            return {"success": False, "error": str(e)}
```

**Transaction guarantees**:
- **Atomicity**: All updates succeed or all fail
- **Consistency**: Database constraints always satisfied (foreign keys, validations)
- **Isolation**: Concurrent tool invocations don't interfere
- **Durability**: Committed changes persist even if server crashes

---

## Database Schema Migration

### New Table: ToolInvocationLog

**Migration script** (`backend/src/migrations/create_tool_invocation_log.py`):

```python
from sqlmodel import SQLModel, create_engine, Session
from src.models.tool_invocation_log import ToolInvocationLog

def create_tool_invocation_log_table():
    """Create ToolInvocationLog table for audit trail"""
    engine = create_engine(os.getenv("DATABASE_URL"))
    SQLModel.metadata.create_all(engine)
    print("✅ ToolInvocationLog table created successfully")

if __name__ == "__main__":
    create_tool_invocation_log_table()
```

### Verification

**Post-migration verification**:
```sql
-- Verify table exists
SELECT table_name FROM information_schema.tables
WHERE table_name = 'toolinvocationlog';

-- Verify indexes
SELECT indexname FROM pg_indexes
WHERE tablename = 'toolinvocationlog';

-- Verify foreign key constraint
SELECT constraint_name, constraint_type
FROM information_schema.table_constraints
WHERE table_name = 'toolinvocationlog';
```

---

## Data Model Compliance

### Constitution Compliance Check

- ✅ **Spec-Driven Agentic Development**: All entities derived from spec requirements
- ✅ **Strong User Isolation**: `user_id` foreign key enforced at database level
- ✅ **Tool-First AI Interaction**: ToolInvocationLog enables audit trail
- ✅ **Stateless Server Design**: No session/state tables; all state persisted
- ✅ **Deterministic Execution**: Immutable audit trail enables replay
- ✅ **Agent Decision Traceability**: ToolInvocationLog records all invocations

### Spec Requirements Coverage

**Functional Requirements Coverage**:
- ✅ FR-006 to FR-031: Task operations supported by Task entity
- ✅ FR-032 to FR-034: User isolation enforced via `user_id` foreign key and query patterns
- ✅ FR-036: Tool invocation logging via ToolInvocationLog entity
- ✅ FR-041 to FR-044: Data persistence via SQLModel + PostgreSQL

**Entity Requirements Coverage** (from spec):
- ✅ Task: All required attributes present (id, title, description, completed, user_id, timestamps)
- ✅ User Context: Passed as user_id parameter (not persisted, validated against User entity)
- ✅ Tool Invocation Log: All required attributes present (timestamp, user_id, tool_name, parameters, result)

---

## Summary

**Entities**:
1. **User** (existing): Authenticated users
2. **Task** (existing): Todo items owned by users
3. **ToolInvocationLog** (new): Audit trail for MCP tool invocations

**Relationships**:
- User → Tasks (1:N)
- User → ToolInvocationLog (1:N)

**Key Design Decisions**:
- Reuse existing User and Task schemas
- Add ToolInvocationLog for compliance with Constitution Principle VII (traceability)
- Enforce user isolation at database level via foreign key constraints and query filtering
- Stateless design: No session tables; all state persisted in Task and ToolInvocationLog
- ACID transactions for data consistency

**Next**: Generate API contracts in `/contracts/` directory
