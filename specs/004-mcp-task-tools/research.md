# Research: MCP Server & Task Tools

**Feature**: 004-mcp-task-tools
**Date**: 2026-02-08
**Status**: Complete

## Research Overview

This document captures research findings for implementing a stateless MCP server that exposes task management tools for AI agents. All research items have been resolved to inform the implementation plan.

## MCP SDK Investigation

### Decision: Use Official MCP Python SDK

**Rationale**: The official MCP SDK provides:
- Standardized protocol implementation for tool discovery and invocation
- Built-in schema registration and validation
- Community support and alignment with MCP standards
- Python-native integration with FastAPI backend

**Alternatives Considered**:
- **Custom MCP implementation**: Rejected due to complexity and maintenance burden
- **Third-party MCP libraries**: Rejected due to maturity concerns and potential protocol drift

**SDK Details**:
- Package: `mcp` (official Python SDK)
- Repository: https://github.com/modelcontextprotocol/python-sdk
- Version: Latest stable (to be determined at implementation)
- Key Features:
  - Server decorator pattern for tool registration
  - Automatic schema generation from Python type hints
  - JSON-RPC 2.0 protocol handling
  - Stdio/HTTP transport support

**Integration Pattern**:
```python
from mcp.server import Server
from mcp.types import Tool

mcp_server = Server("todo-task-tools")

@mcp_server.tool()
async def add_task(user_id: str, title: str, description: Optional[str]) -> dict:
    """Create a new task for the user"""
    # Implementation
    pass
```

## MCP Server Architecture

### Decision: Separate MCP Server Process

**Rationale**:
- **Isolation**: MCP server runs independently from FastAPI HTTP API
- **Statelessness**: Each MCP connection is stateless, no shared memory
- **Scalability**: Multiple MCP server instances can run behind load balancer
- **Modularity**: Clean separation between HTTP API and MCP tool interface

**Architecture**:
- **Entry Point**: `backend/src/mcp/server.py` - Main MCP server initialization
- **Tool Handlers**: `backend/src/mcp/tools/` - Individual tool implementations
- **Database Layer**: Reuse existing `backend/src/database/` and `backend/src/models/`
- **Configuration**: Extend existing `backend/src/config/settings.py`

**Transport Layer**: Stdio (recommended for Phase 3)
- **Why Stdio**: Simplest for local development and agent integration
- **Future**: Can upgrade to HTTP/WebSocket for remote access

**Alternatives Considered**:
- **MCP server embedded in FastAPI**: Rejected due to complexity in mixing protocols
- **HTTP-only MCP**: Rejected due to additional infrastructure requirements for hackathon timeline

## Database Schema Reuse

### Decision: Extend Existing Task Schema

**Rationale**: The existing `Task` model (`backend/src/models/task.py`) already implements:
- Task entity with title, description, completed status
- User ownership via `user_id` foreign key
- Timestamps (created_at, updated_at)
- SQLModel ORM integration

**Existing Schema Analysis**:
```python
class Task(TaskBase, table=True):
    id: uuid.UUID = Field(default=None, primary_key=True)
    user_id: uuid.UUID = Field(foreign_key="user.id", nullable=False, index=True)
    title: str = Field(min_length=1, max_length=255, nullable=False)
    description: Optional[str] = Field(default=None, max_length=1000)
    completed: bool = Field(default=False)
    created_at: Optional[datetime] = Field(default=None)
    updated_at: Optional[datetime] = Field(default=None)
```

**Alignment with Spec Requirements**: ✅ Complete
- ✅ Unique identifier (task_id): `id: uuid.UUID`
- ✅ User ownership: `user_id: uuid.UUID` with foreign key
- ✅ Title: `title: str` with validation (min_length=1, max_length=255)
- ✅ Description: `description: Optional[str]` with max_length=1000
- ✅ Completion status: `completed: bool`
- ✅ Timestamps: `created_at`, `updated_at`

**Additional Schema Needed**:
- **ToolInvocationLog**: New table for audit trail (per FR-036)
  ```python
  class ToolInvocationLog(SQLModel, table=True):
      id: uuid.UUID = Field(default=None, primary_key=True)
      timestamp: datetime = Field(default=datetime.utcnow)
      user_id: uuid.UUID = Field(foreign_key="user.id", index=True)
      tool_name: str = Field(max_length=100, index=True)
      parameters: dict = Field(sa_column=Column(JSON))
      result: Optional[dict] = Field(sa_column=Column(JSON), default=None)
      error: Optional[str] = Field(default=None)
      execution_duration_ms: Optional[int] = Field(default=None)
  ```

## Statelessness Strategy

### Decision: Database-Only State Management

**Rationale**: Constitution requires stateless MCP tools (Principle IV). Strategy:
- **No in-memory caches**: Each tool invocation loads state from database
- **No session storage**: user_id passed as parameter on every call
- **No tool-internal state**: Tools are pure functions of parameters + database
- **Idempotency**: Where possible, tools should be idempotent (e.g., complete_task)

**Implementation Pattern**:
```python
@mcp_server.tool()
async def add_task(user_id: str, title: str, description: Optional[str]) -> dict:
    """Stateless tool: No session, no cache, pure database operation"""

    # 1. Create new database session per invocation
    with Session(engine) as session:
        # 2. Validate user exists
        user = session.get(User, uuid.UUID(user_id))
        if not user:
            return {"success": False, "error": "User not found"}

        # 3. Create and persist task
        task = Task(user_id=uuid.UUID(user_id), title=title, description=description)
        session.add(task)
        session.commit()
        session.refresh(task)

        # 4. Log invocation
        log_invocation(user_id, "add_task", {"title": title}, {"task_id": str(task.id)})

        # 5. Return result (no state retained)
        return {"success": True, "task_id": str(task.id), "title": task.title}

    # Session closed, no state retained
```

**Alternatives Considered**:
- **Redis caching**: Rejected (violates statelessness requirement)
- **In-memory session cache**: Rejected (violates statelessness requirement)

## User Isolation Strategy

### Decision: Database-Level Ownership Validation

**Rationale**: Constitution requires user isolation at database query level (Principle II).

**Implementation Strategy**:
1. **Every database query filters by user_id**:
   ```python
   # WRONG: Returns task regardless of ownership
   task = session.get(Task, task_id)

   # CORRECT: Filters by user_id
   task = session.exec(
       select(Task).where(Task.id == task_id).where(Task.user_id == user_id)
   ).first()
   ```

2. **Foreign key constraints**: Enforce referential integrity at database level
3. **No exception cases**: Even for administrative operations, user_id is always validated

**Ownership Validation Pattern**:
```python
def validate_task_ownership(session: Session, task_id: UUID, user_id: UUID) -> Task:
    """Validate task exists and belongs to user"""
    task = session.exec(
        select(Task).where(Task.id == task_id).where(Task.user_id == user_id)
    ).first()

    if not task:
        # Distinguish between "not found" and "not owned" via error message
        # But for security, don't reveal whether task exists
        raise HTTPException(status_code=404, detail="Task not found")

    return task
```

**Alternatives Considered**:
- **Application-level filtering**: Rejected (less secure, prone to bugs)
- **Row-level security (RLS)**: Considered but rejected for Phase 3 (complexity)

## Error Handling Strategy

### Decision: Structured Error Responses

**Rationale**: Spec FR-037 requires structured error responses with error codes and human-readable messages.

**Error Response Format**:
```python
{
    "success": False,
    "error": {
        "code": "TASK_NOT_FOUND",
        "message": "Task not found or access denied",
        "details": {}
    }
}
```

**Error Categories**:
1. **Validation Errors (400-level)**:
   - `INVALID_INPUT`: Missing or malformed parameters
   - `VALIDATION_FAILED`: Parameter validation failed (e.g., empty title)

2. **Authorization Errors (403-level)**:
   - `ACCESS_DENIED`: User does not have permission (ownership validation)

3. **Not Found Errors (404-level)**:
   - `USER_NOT_FOUND`: Provided user_id does not exist
   - `TASK_NOT_FOUND`: Task does not exist or user doesn't own it

4. **Server Errors (500-level)**:
   - `DATABASE_ERROR`: Database operation failed
   - `INTERNAL_ERROR`: Unexpected server error

**Implementation Pattern**:
```python
def error_response(code: str, message: str, details: dict = None) -> dict:
    """Standardized error response format"""
    return {
        "success": False,
        "error": {
            "code": code,
            "message": message,
            "details": details or {}
        }
    }

def success_response(data: dict) -> dict:
    """Standardized success response format"""
    return {
        "success": True,
        "data": data
    }
```

## Tool Naming Conventions

### Decision: Snake Case Tool Names

**Rationale**: Aligns with Python conventions and existing codebase style.

**Tool Names**:
- `add_task` (not `createTask` or `CreateTask`)
- `list_tasks` (not `getTasks` or `GetTasks`)
- `complete_task` (not `markTaskCompleted`)
- `update_task` (not `modifyTask`)
- `delete_task` (not `removeTask`)

**Parameter Naming**:
- `user_id`: UUID string (required for all tools)
- `task_id`: UUID string (for operations on specific tasks)
- `title`: String (required for add_task, optional for update_task)
- `description`: Optional string
- `completed`: Boolean (for update_task, complete_task)

## Logging and Traceability

### Decision: Database-Backed Invocation Logging

**Rationale**: Constitution requires all tool invocations logged for traceability (Principle VII).

**Logging Strategy**:
1. **Every tool invocation logged to ToolInvocationLog table**:
   - Timestamp
   - User ID
   - Tool name
   - Parameters (JSON)
   - Result (JSON) or Error (string)
   - Execution duration (milliseconds)

2. **Contextual logging for debugging**:
   - Use Python `logging` module for server-level logs
   - Log levels: INFO (normal operations), ERROR (failures), DEBUG (detailed tracing)

3. **Performance monitoring**:
   - Track execution time per tool
   - Identify slow operations

**Implementation Pattern**:
```python
import time
from contextlib import contextmanager

@contextmanager
def log_tool_invocation(session: Session, user_id: str, tool_name: str, params: dict):
    """Context manager for logging tool execution"""
    start_time = time.time()
    log_entry = ToolInvocationLog(
        user_id=uuid.UUID(user_id),
        tool_name=tool_name,
        parameters=params
    )
    session.add(log_entry)

    try:
        yield log_entry
        # Success: Record result
        log_entry.execution_duration_ms = int((time.time() - start_time) * 1000)
        session.commit()
    except Exception as e:
        # Failure: Record error
        log_entry.error = str(e)
        log_entry.execution_duration_ms = int((time.time() - start_time) * 1000)
        session.commit()
        raise
```

## Testing Strategy

### Decision: Unit Tests for Tool Logic, Integration Tests for MCP Protocol

**Rationale**: Ensure both tool correctness and MCP protocol compliance.

**Unit Tests** (`backend/tests/mcp/test_tools.py`):
- Test each tool function in isolation
- Mock database session
- Validate business logic (ownership validation, error handling)
- Test edge cases (missing parameters, invalid user_id, etc.)

**Integration Tests** (`backend/tests/mcp/test_mcp_server.py`):
- Test MCP server startup and tool registration
- Test tool invocation via MCP protocol
- Validate response formats match spec
- Test user isolation enforcement

**Test Coverage Targets**:
- Unit tests: 80%+ coverage of tool logic
- Integration tests: All 5 tools invoked successfully
- Edge cases: All 8 edge cases from spec tested

## Dependencies

### Decision: Minimal Additional Dependencies

**New Dependencies Required**:
1. **MCP SDK**: `mcp` (official Python SDK)
2. **Testing**: `pytest-asyncio` (for async MCP server testing)

**Reuse Existing Dependencies**:
- `fastapi`: Existing HTTP API (MCP server separate but co-located)
- `sqlmodel`: Existing ORM
- `psycopg2-binary`: Existing PostgreSQL driver
- `python-dotenv`: Existing environment configuration
- `pytest`: Existing test framework

**Updated requirements.txt**:
```
# Existing (unchanged)
fastapi==0.115.0
uvicorn[standard]==0.32.0
sqlmodel==0.0.22
psycopg2-binary==2.9.9
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
bcrypt==4.0.1
python-multipart==0.0.20
python-dotenv==1.0.1
pydantic[email]==2.10.0
pydantic-settings==2.6.1
slowapi==0.1.9
uuid==1.30
pytest==8.3.3
httpx==0.27.2

# New for MCP
mcp>=0.1.0  # Official MCP Python SDK
pytest-asyncio>=0.23.0  # Async testing support
```

## Performance Considerations

### Decision: Optimize for Simplicity First

**Rationale**: Phase 3 hackathon timeline favors simplicity over premature optimization.

**Performance Targets** (from spec SC-002):
- **p95 latency**: Under 500ms per tool invocation
- **Concurrency**: 100 concurrent invocations without degradation

**Optimization Strategies**:
1. **Database connection pooling**: Reuse existing connection pool from SQLModel
2. **Efficient queries**: Use indexed columns (user_id, task_id)
3. **Minimal serialization**: JSON only for responses, no intermediate conversions
4. **Async I/O**: Use async/await for MCP server (non-blocking)

**Performance Monitoring**:
- Log execution duration for every tool invocation
- Set up alerts if p95 latency exceeds 500ms

**Alternatives Considered**:
- **Redis caching**: Rejected (violates statelessness)
- **Database read replicas**: Rejected (overkill for Phase 3)

## Security Considerations

### Decision: Defense in Depth

**Security Layers**:
1. **User ID Validation**: Every tool validates user_id exists in database
2. **Ownership Validation**: Every task operation validates user owns the task
3. **Input Sanitization**: SQLModel handles SQL injection via parameterized queries
4. **Parameter Validation**: Type hints + Pydantic validation
5. **Error Message Safety**: Don't leak internal details in error messages

**Security Checklist** (aligned with constitution):
- ✅ No direct database access from agents (only through tools)
- ✅ User isolation enforced at database query level
- ✅ No hardcoded secrets (use environment variables)
- ✅ All inputs validated and sanitized
- ✅ Error messages don't reveal sensitive information

## Deployment Considerations

### Decision: Local Development First

**Development Environment**:
- MCP server runs as separate process from FastAPI HTTP API
- Stdio transport for local agent integration
- Shared Neon PostgreSQL database

**Startup Sequence**:
1. Start FastAPI HTTP API (existing): `uvicorn src.main:app`
2. Start MCP server (new): `python -m src.mcp.server`
3. Agent connects to MCP server via stdio

**Future Enhancements** (out of scope for Phase 3):
- Docker containerization
- HTTP transport for remote access
- Load balancing for scalability

## Summary

All research items resolved. Key decisions:
1. ✅ Use official MCP Python SDK
2. ✅ Separate MCP server process (stdio transport)
3. ✅ Reuse existing Task schema
4. ✅ Add ToolInvocationLog table for audit trail
5. ✅ Stateless tool implementation (no caching, no sessions)
6. ✅ Database-level user isolation (query filtering by user_id)
7. ✅ Structured error responses with error codes
8. ✅ Database-backed invocation logging for traceability
9. ✅ Unit + integration test strategy
10. ✅ Minimal new dependencies (mcp, pytest-asyncio)

**Ready for Phase 1: Design & Contracts**
