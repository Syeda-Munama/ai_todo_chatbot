# MCP Task Tools - Server Documentation

## Overview

This directory contains the Model Context Protocol (MCP) server implementation for Todo AI Chatbot task management tools. The MCP server exposes 5 tools for CRUD operations on tasks, with strong guarantees for user isolation, statelessness, and deterministic execution.

## Architecture

### Design Principles (Constitution v2.0.0)

1. **Stateless Server Design** (Principle III)
   - No in-memory session state
   - New database session per tool invocation
   - Server restart doesn't affect task persistence

2. **Tool-First AI Interaction** (Principle IV)
   - All task mutations exclusively through MCP tools
   - No direct database access from AI agents
   - Consistent interface for all operations

3. **Deterministic Execution** (Principle V)
   - Same inputs produce same outputs
   - Audit trail enables replay
   - No randomness in tool logic

4. **Agent Decision Traceability** (Principle VII)
   - All tool invocations logged to ToolInvocationLog table
   - Parameters, results, and execution duration recorded
   - Full audit trail for debugging and analysis

## Directory Structure

```
backend/src/mcp/
├── __init__.py              # Package exports
├── server.py                # MCP server initialization and tool registration
├── responses.py             # Standardized success/error response builders
├── logging.py               # Audit logging context manager
├── sanitization.py          # Input sanitization utilities
├── tools/                   # Tool implementation modules
│   ├── add_task.py          # Create new task
│   ├── list_tasks.py        # List user tasks with filtering
│   ├── complete_task.py     # Mark task as completed
│   ├── update_task.py       # Update task title/description
│   └── delete_task.py       # Permanently delete task
└── README.md                # This file
```

## MCP Tools

### 1. add_task

Create a new task for the authenticated user.

**Parameters:**
- `user_id` (str, required): User ID (UUID format)
- `title` (str, required): Task title (1-255 characters)
- `description` (str, optional): Task description (max 1000 characters)

**Returns:**
```python
{
    "success": True,
    "data": {
        "task_id": "uuid-string",
        "title": "Task Title",
        "description": "Task Description",
        "completed": False,
        "created_at": "2025-01-15T10:30:00Z",
        "updated_at": "2025-01-15T10:30:00Z"
    }
}
```

**Example:**
```python
from src.mcp.tools.add_task import add_task
from src.database.session import get_session

with get_session() as session:
    result = add_task(
        session,
        user_id="abc-123-def-456",
        title="Buy groceries",
        description="Milk, eggs, bread"
    )
    if result["success"]:
        print(f"Task created: {result['data']['task_id']}")
```

**Error Cases:**
- `INVALID_INPUT`: Invalid user_id format (must be valid UUID)
- `USER_NOT_FOUND`: User doesn't exist
- `VALIDATION_FAILED`: Title is empty or exceeds 255 characters, description exceeds 1000 characters

---

### 2. list_tasks

List all tasks for a specific user with optional status filtering.

**Parameters:**
- `user_id` (str, required): User ID (UUID format)
- `status_filter` (str, optional): Filter by completion status
  - `"all"` (default): Return all tasks
  - `"active"`: Return only incomplete tasks
  - `"completed"`: Return only completed tasks

**Returns:**
```python
{
    "success": True,
    "data": {
        "tasks": [
            {
                "task_id": "uuid-string",
                "title": "Task Title",
                "description": "Task Description",
                "completed": False,
                "created_at": "2025-01-15T10:30:00Z",
                "updated_at": "2025-01-15T10:30:00Z"
            }
        ],
        "count": 1
    }
}
```

**Example:**
```python
from src.mcp.tools.list_tasks import list_tasks
from src.database.session import get_session

with get_session() as session:
    # List all active tasks
    result = list_tasks(
        session,
        user_id="abc-123-def-456",
        status_filter="active"
    )
    if result["success"]:
        print(f"Active tasks: {result['data']['count']}")
        for task in result['data']['tasks']:
            print(f"- {task['title']}")
```

**Error Cases:**
- `INVALID_INPUT`: Invalid user_id format
- `INVALID_INPUT`: Invalid status_filter (must be "all", "active", or "completed")

---

### 3. complete_task

Mark a task as completed.

**Parameters:**
- `user_id` (str, required): User ID (UUID format)
- `task_id` (str, required): Task ID (UUID format)

**Returns:**
```python
{
    "success": True,
    "data": {
        "task_id": "uuid-string",
        "title": "Task Title",
        "description": "Task Description",
        "completed": True,
        "updated_at": "2025-01-15T11:00:00Z"
    }
}
```

**Example:**
```python
from src.mcp.tools.complete_task import complete_task
from src.database.session import get_session

with get_session() as session:
    result = complete_task(
        session,
        user_id="abc-123-def-456",
        task_id="task-uuid-here"
    )
    if result["success"]:
        print(f"Task completed: {result['data']['title']}")
```

**Error Cases:**
- `INVALID_INPUT`: Invalid user_id or task_id format
- `TASK_NOT_FOUND`: Task doesn't exist or access denied (ownership validation)

**Idempotency:** If task is already completed, still returns success (no error).

---

### 4. update_task

Update task title and/or description.

**Parameters:**
- `user_id` (str, required): User ID (UUID format)
- `task_id` (str, required): Task ID (UUID format)
- `title` (str, optional): New task title (1-255 characters)
- `description` (str, optional): New task description (max 1000 characters, or null to clear)

**Returns:**
```python
{
    "success": True,
    "data": {
        "task_id": "uuid-string",
        "title": "Updated Title",
        "description": "Updated Description",
        "completed": False,
        "updated_at": "2025-01-15T11:30:00Z"
    }
}
```

**Example:**
```python
from src.mcp.tools.update_task import update_task
from src.database.session import get_session

with get_session() as session:
    # Update only title
    result = update_task(
        session,
        user_id="abc-123-def-456",
        task_id="task-uuid-here",
        title="Updated title"
    )

    # Update both title and description
    result = update_task(
        session,
        user_id="abc-123-def-456",
        task_id="task-uuid-here",
        title="Updated title",
        description="Updated description"
    )

    # Clear description
    result = update_task(
        session,
        user_id="abc-123-def-456",
        task_id="task-uuid-here",
        description=None
    )
```

**Error Cases:**
- `INVALID_INPUT`: Invalid user_id or task_id format
- `VALIDATION_FAILED`: No fields provided (at least one of title or description required)
- `VALIDATION_FAILED`: Title is empty or exceeds 255 characters, description exceeds 1000 characters
- `TASK_NOT_FOUND`: Task doesn't exist or access denied (ownership validation)

**Partial Updates:** Only provided fields are updated. If no changes made, returns success with `"note": "No changes were made"`.

---

### 5. delete_task

Permanently delete a task.

**Parameters:**
- `user_id` (str, required): User ID (UUID format)
- `task_id` (str, required): Task ID (UUID format)

**Returns:**
```python
{
    "success": True,
    "data": {
        "message": "Task deleted successfully",
        "task_id": "uuid-string"
    }
}
```

**Example:**
```python
from src.mcp.tools.delete_task import delete_task
from src.database.session import get_session

with get_session() as session:
    result = delete_task(
        session,
        user_id="abc-123-def-456",
        task_id="task-uuid-here"
    )
    if result["success"]:
        print(f"Task deleted: {result['data']['task_id']}")
```

**Error Cases:**
- `INVALID_INPUT`: Invalid user_id or task_id format
- `TASK_NOT_FOUND`: Task doesn't exist or access denied (ownership validation)

**Warning:** Deletion is permanent. Cannot be undone.

---

## Standard Response Format

### Success Response
```python
{
    "success": True,
    "data": {
        # Response-specific data
    }
}
```

### Error Response
```python
{
    "success": False,
    "error": {
        "code": "ERROR_CODE",
        "message": "Human-readable error message",
        "details": {
            # Additional error context
        }
    }
}
```

### Error Codes

| Code | Description |
|------|-------------|
| `VALIDATION_FAILED` | Input validation failed (e.g., empty title, exceeds max length) |
| `INVALID_INPUT` | Invalid input format (e.g., UUID format, invalid status_filter) |
| `ACCESS_DENIED` | Access denied (generic authorization error) |
| `USER_NOT_FOUND` | User doesn't exist or access denied |
| `TASK_NOT_FOUND` | Task doesn't exist or access denied (ownership validation) |
| `DATABASE_ERROR` | Database operation failed (transaction rolled back) |
| `INTERNAL_ERROR` | Unexpected server error |

---

## Security & User Isolation

### Database-Level Ownership Validation

All tools enforce user isolation at the database level using SQLModel queries with ownership filters:

```python
# Ownership validation pattern used in all tools
task = session.exec(
    select(Task)
    .where(Task.id == task_uuid)
    .where(Task.user_id == user_uuid)  # Database-level filter
).first()

if not task:
    return error_response(
        ErrorCodes.TASK_NOT_FOUND,
        "Task not found or access denied"
    )
```

**Guarantee:** Even if application code has bugs, database queries enforce ownership. User A cannot access User B's tasks.

### Input Sanitization

All user inputs are sanitized to prevent injection attacks:

- **UUIDs:** Validated against UUID format regex
- **Titles:** Control characters removed, max 255 characters, whitespace normalized
- **Descriptions:** Control characters removed, max 1000 characters, whitespace normalized, null values handled

See `sanitization.py` for implementation details.

---

## Audit Logging

All tool invocations are automatically logged to the `ToolInvocationLog` table:

```python
{
    "timestamp": "2025-01-15T10:30:00Z",
    "user_id": "uuid-string",
    "tool_name": "add_task",
    "parameters": {
        "title": "Buy groceries",
        "description": "Milk, eggs"
    },
    "result": {
        "task_id": "uuid-string",
        "title": "Buy groceries"
    },
    "error": null,
    "execution_duration_ms": 45
}
```

**Purpose:**
- Debugging and troubleshooting
- Performance monitoring (p95 latency tracking)
- Audit trail for compliance
- Determinism verification (replay capability)

---

## MCP Server Initialization

The MCP server is initialized in `server.py` using the official Python MCP SDK:

```python
from mcp.server import Server

mcp_server = Server("todo-task-tools")

@mcp_server.tool()
async def add_task(user_id: str, title: str, description: Optional[str] = None) -> dict:
    from src.database.session import get_session
    from src.mcp.tools.add_task import add_task

    with get_session() as session:
        return add_task(session, user_id, title, description)
```

**Transport:** stdio (JSON-RPC 2.0)
**Protocol:** Model Context Protocol (MCP)

---

## Testing

### Running Tests

```bash
# Run all MCP tests
pytest backend/tests/mcp/

# Run specific test file
pytest backend/tests/mcp/test_tools.py

# Run with coverage
pytest backend/tests/mcp/ --cov=backend/src/mcp --cov-report=html
```

### Test Coverage

- **Unit Tests** (`test_tools.py`): Success paths, validation errors, user not found scenarios
- **Integration Tests** (`test_mcp_server.py`): Server initialization, tool discovery, concurrent connections
- **Security Tests** (`test_security.py`): Cross-user data leakage, ownership validation
- **Performance Tests** (`test_performance.py`): p95 latency, concurrent invocations
- **Validation Tests** (`test_validation.py`): Statelessness, determinism

---

## Troubleshooting

### Issue: "Invalid user_id format"

**Cause:** user_id parameter is not a valid UUID string.

**Solution:** Ensure user_id is in format `xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx` (lowercase or uppercase).

**Example:**
```python
# Incorrect
user_id = "user_123"

# Correct
user_id = "f47ac10b-58cc-4372-a567-0e02b2c3d479"
```

---

### Issue: "User not found or access denied"

**Cause:** User doesn't exist in database.

**Solution:** Verify user exists before invoking tool:

```python
from sqlmodel import Session
from src.models.user import User

user = session.get(User, uuid.UUID(user_id))
if not user:
    # Handle user not found
    pass
```

---

### Issue: "Task not found or access denied"

**Cause:** Either:
1. Task doesn't exist
2. Task exists but belongs to different user (ownership validation)

**Solution:** Verify task_id and ownership:

```python
task = session.exec(
    select(Task)
    .where(Task.id == task_uuid)
    .where(Task.user_id == user_uuid)
).first()

if not task:
    # Task doesn't exist OR user doesn't own it
    pass
```

---

### Issue: Database errors during high concurrency

**Cause:** Transaction conflicts or connection pool exhaustion.

**Solution:**
1. Check database connection pool settings
2. Ensure all sessions use context managers (`with get_session() as session:`)
3. Verify transactions are committed or rolled back properly

---

### Issue: Performance degradation

**Cause:** Missing database indexes or N+1 queries.

**Solution:**
1. Verify `ToolInvocationLog` has indexes on `timestamp`, `user_id`, `tool_name`
2. Check `Task` table has foreign key index on `user_id`
3. Use `explain analyze` to identify slow queries

---

## Performance Targets

| Metric | Target | Measured By |
|--------|--------|-------------|
| p95 Latency | < 500ms | `test_performance.py::test_p95_latency` |
| Concurrent Invocations | 100+ concurrent | `test_performance.py::test_concurrent_invocations` |
| Database Query Time | < 100ms | ToolInvocationLog.execution_duration_ms |

---

## Future Enhancements

Potential improvements for future phases:

1. **Pagination** for `list_tasks` (return tasks in pages of 50)
2. **Sorting** options (by created_at, updated_at, title)
3. **Bulk operations** (bulk_create, bulk_complete, bulk_delete)
4. **Task due dates** and reminders
5. **Task categories/tags** for organization
6. **Search functionality** (full-text search on titles/descriptions)
7. **Task priorities** (high, medium, low)
8. **Subtasks** for hierarchical task management

---

## Additional Documentation

- **Specification:** `specs/004-mcp-task-tools/spec.md`
- **Implementation Plan:** `specs/004-mcp-task-tools/plan.md`
- **Tasks:** `specs/004-mcp-task-tools/tasks.md`
- **Constitution:** `.specify/memory/constitution.md`

---

## Support

For issues or questions:
1. Check this README for common solutions
2. Review test files for usage examples
3. Check ToolInvocationLog table for execution history
4. Review error responses for detailed error context

---

**Version:** 1.0.0
**Last Updated:** 2025-01-15
**MCP SDK Version:** 0.1.0
**Constitution Version:** 2.0.0
