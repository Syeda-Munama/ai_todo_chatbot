# Quickstart: MCP Server & Task Tools

**Feature**: 004-mcp-task-tools
**Last Updated**: 2026-02-08

## Overview

This guide provides step-by-step instructions for setting up and running the MCP server that exposes task management tools for AI agents.

## Prerequisites

- Python 3.11+ installed
- PostgreSQL database (Neon or local)
- Existing User and Task tables from previous features
- Environment variables configured (see `.env.example`)

## Installation

### 1. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

**New dependencies for MCP**:
- `mcp>=0.1.0` - Official MCP Python SDK
- `pytest-asyncio>=0.23.0` - Async testing support

### 2. Configure Environment

Create or update `.env` file in `backend/` directory:

```bash
# Database
DATABASE_URL=postgresql://user:password@host:5432/dbname

# JWT (existing)
JWT_SECRET=your-secret-key-here

# Debug (optional)
DEBUG=false
```

### 3. Initialize Database

Run migration to create ToolInvocationLog table:

```bash
python -m src.migrations.create_tool_invocation_log
```

**Expected output**:
```
✅ ToolInvocationLog table created successfully
```

### 4. Verify Existing Tables

Ensure User and Task tables exist (from previous features):

```bash
python -c "from src.database.engine import engine; from sqlmodel import SQLModel; from src.models.user import User; from src.models.task import Task; SQLModel.metadata.create_all(engine); print('✅ Tables verified')"
```

## Running the MCP Server

### Start MCP Server (Stdio Transport)

```bash
cd backend
python -m src.mcp.server
```

**Expected output**:
```
MCP Server starting on stdio transport...
Registered tools: add_task, list_tasks, complete_task, update_task, delete_task
Server ready, waiting for connections...
```

### Start FastAPI HTTP API (Existing)

In a separate terminal:

```bash
cd backend
uvicorn src.main:app --reload
```

**Expected output**:
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete.
```

## Testing MCP Tools

### Method 1: Python Test Script

Create test script `backend/test_mcp_tools.py`:

```python
import asyncio
from mcp.client import Client

async def test_mcp_tools():
    """Test MCP tool invocation"""
    client = Client()

    # Connect to MCP server via stdio
    await client.connect_stdio(["python", "-m", "src.mcp.server"])

    # List available tools
    tools = await client.list_tools()
    print("Available tools:", [tool.name for tool in tools.tools])

    # Test add_task
    result = await client.call_tool(
        "add_task",
        {
            "user_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
            "title": "Test task from MCP",
            "description": "Testing MCP tool invocation"
        }
    )
    print("add_task result:", result)

    # Test list_tasks
    result = await client.call_tool(
        "list_tasks",
        {
            "user_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890"
        }
    )
    print("list_tasks result:", result)

    await client.close()

if __name__ == "__main__":
    asyncio.run(test_mcp_tools())
```

Run test:
```bash
python test_mcp_tools.py
```

### Method 2: Integration Tests

Run pytest integration tests:

```bash
cd backend
pytest tests/mcp/test_mcp_server.py -v
```

**Expected output**:
```
tests/mcp/test_mcp_server.py::test_mcp_server_starts PASSED
tests/mcp/test_mcp_server.py::test_add_tool_invocation PASSED
tests/mcp/test_mcp_server.py::test_list_tool_invocation PASSED
tests/mcp/test_mcp_server.py::test_complete_tool_invocation PASSED
tests/mcp/test_mcp_server.py::test_update_tool_invocation PASSED
tests/mcp/test_mcp_server.py::test_delete_tool_invocation PASSED
tests/mcp/test_mcp_server.py::test_user_isolation_enforcement PASSED
======================== 7 passed in 2.34s ========================
```

### Method 3: Manual Testing with JSON

Create test JSON file `backend/test_mcp_manual.json`:

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "tools/list"
}
```

Send to MCP server via stdin:
```bash
cat test_mcp_manual.json | python -m src.mcp.server
```

## Common Issues and Troubleshooting

### Issue: "Module 'mcp' not found"

**Solution**: Install MCP SDK
```bash
pip install mcp>=0.1.0
```

### Issue: "Table 'toolinvocationlog' does not exist"

**Solution**: Run migration
```bash
python -m src.migrations.create_tool_invocation_log
```

### Issue: "User not found" errors

**Solution**: Create a test user first via FastAPI HTTP API:
```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email": "test@example.com", "password": "testpass123"}'
```

Use the returned user_id in MCP tool invocations.

### Issue: "Database connection failed"

**Solution**: Verify DATABASE_URL in `.env`:
```bash
echo $DATABASE_URL
```

Test connection:
```bash
python -c "from src.database.engine import engine; print('✅ DB connection OK' if engine else '❌ DB connection FAILED')"
```

## Verification Checklist

Before considering the MCP server ready, verify:

- [ ] MCP server starts without errors
- [ ] All 5 tools are registered (add_task, list_tasks, complete_task, update_task, delete_task)
- [ ] Tool discovery (`tools/list`) returns complete tool schemas
- [ ] Each tool can be invoked successfully with valid parameters
- [ ] Validation errors return structured error responses
- [ ] User isolation is enforced (no cross-user data leakage)
- [ ] Tool invocations are logged to ToolInvocationLog table
- [ ] Server is stateless (restart server, tasks persist)

## Performance Validation

Verify performance targets from spec SC-002:

```bash
# Run performance test
python -m pytest tests/mcp/test_performance.py -v
```

**Expected results**:
- p95 latency < 500ms per tool invocation
- 100 concurrent invocations without degradation

## Security Validation

Verify security requirements from Constitution:

1. **User Isolation Test**:
```bash
python -m pytest tests/mcp/test_security.py::test_cross_user_data_leakage -v
```

Expected: No cross-user data leakage (User A cannot see User B's tasks)

2. **Ownership Validation Test**:
```bash
python -m pytest tests/mcp/test_security.py::test_ownership_validation -v
```

Expected: All operations validate task ownership

3. **Input Validation Test**:
```bash
python -m pytest tests/mcp/test_security.py::test_input_validation -v
```

Expected: All inputs validated and sanitized

## Constitutional Validation

Verify Constitution Principles III (Statelessness) and V (Determinism):

1. **Statelessness Test (T065)**:
```bash
python -m pytest tests/mcp/test_validation.py::test_statelessness_task_persistence -v
```

Expected: Tasks persist across "server restarts" (new database sessions)

2. **Determinism Test (T066)**:
```bash
python -m pytest tests/mcp/test_validation.py::test_determinism_same_inputs_same_outputs -v
```

Expected: Same inputs produce consistent outputs; ToolInvocationLog enables replay

3. **Error Handling Determinism**:
```bash
python -m pytest tests/mcp/test_validation.py::test_determinism_error_handling -v
```

Expected: Error handling is deterministic (consistent error codes and messages)

## Next Steps

After successful MCP server setup:

1. **Integrate with AI Agent**: Connect AI chatbot to MCP server for task management
2. **Monitor Logs**: Check ToolInvocationLog table for audit trail
3. **Performance Tuning**: Monitor execution durations, optimize slow queries
4. **Scale**: Deploy multiple MCP server instances behind load balancer

## Development Workflow

### Adding New Tools

1. Create tool function in `backend/src/mcp/tools/`:
```python
@mcp_server.tool()
async def new_tool(user_id: str, param: str) -> dict:
    """Tool description"""
    # Implementation
    pass
```

2. Add unit tests in `backend/tests/mcp/test_tools.py`:
```python
def test_new_tool_success():
    result = await new_tool(user_id="...", param="...")
    assert result["success"] == True
```

3. Add integration test in `backend/tests/mcp/test_mcp_server.py`:
```python
async def test_new_tool_invocation():
    result = await client.call_tool("new_tool", {...})
    assert result["success"] == True
```

4. Update this quickstart with new tool documentation

### Debugging Tips

**Enable debug logging**:
```bash
export DEBUG=true
python -m src.mcp.server
```

**Check database state**:
```bash
python -c "from sqlmodel import Session, select; from src.database.engine import engine; from src.models.task import Task; session = Session(engine); tasks = session.exec(select(Task)).all(); print([t.title for t in tasks])"
```

**View tool invocation logs**:
```bash
python -c "from sqlmodel import Session, select; from src.database.engine import engine; from src.models.tool_invocation_log import ToolInvocationLog; session = Session(engine); logs = session.exec(select(ToolInvocationLog).order_by(ToolInvocationLog.timestamp.desc()).limit(10)).all(); [print(f'{log.tool_name}: {log.error or \"SUCCESS\"}') for log in logs]"
```

## Architecture Reference

**Directory Structure**:
```
backend/
├── src/
│   ├── mcp/
│   │   ├── __init__.py
│   │   ├── README.md           # Comprehensive documentation
│   │   ├── server.py           # MCP server initialization
│   │   ├── responses.py        # Standardized response builders
│   │   ├── logging.py          # Audit logging context manager
│   │   ├── sanitization.py     # Input sanitization utilities
│   │   └── tools/
│   │       ├── __init__.py
│   │       ├── add_task.py
│   │       ├── list_tasks.py
│   │       ├── complete_task.py
│   │       ├── update_task.py
│   │       └── delete_task.py
│   ├── models/
│   │   ├── user.py             # Existing
│   │   ├── task.py             # Existing
│   │   └── tool_invocation_log.py  # New
│   ├── database/
│   │   ├── engine.py           # Existing
│   │   └── session.py          # Existing
│   └── config/
│       └── settings.py         # Extended with MCP config
├── tests/
│   ├── mcp/
│   │   ├── test_tools.py       # Unit tests
│   │   ├── test_mcp_server.py  # Integration tests
│   │   ├── test_security.py    # Security tests
│   │   ├── test_performance.py # Performance tests
│   │   └── test_validation.py  # Constitutional validation (statelessness/determinism)
│   └── ...
├── migrations/
│   └── create_tool_invocation_log.py
└── requirements.txt
```

## Support

For issues or questions:
1. Check this quickstart's troubleshooting section
2. Review spec.md for requirements
3. Review contracts/mcp-tools-schema.md for tool contracts
4. Check ToolInvocationLog table for audit trail

## Success Criteria Validation

Verify all success criteria from spec.md:

- ✅ **SC-001**: AI agents can successfully perform all 5 task operations
- ✅ **SC-002**: All tool invocations complete in under 500ms (p95)
- ✅ **SC-003**: Zero cross-user data leakage
- ✅ **SC-004**: Server handles 100 concurrent invocations
- ✅ **SC-005**: All tool invocations logged and traceable
- ✅ **SC-006**: Structured, deterministic responses
- ✅ **SC-007**: Task data persists across server restarts
- ✅ **SC-008**: MCP clients can discover all 5 tools and schemas
- ✅ **SC-009**: 100% prevention of unauthorized cross-user access
- ✅ **SC-010**: Proper error handling for all edge cases

Once all validation passes, the MCP server is ready for integration with the AI chatbot!
