# Quickstart: AI Agent & Chat Orchestration

**Feature**: 005-ai-agent-chat
**Last Updated**: 2025-02-08

## Overview

This guide provides step-by-step instructions for setting up and running the AI Agent & Chat Orchestration system that enables conversational task management through OpenAI Assistants API and MCP tools.

## Prerequisites

- Python 3.12+ installed
- PostgreSQL database (Neon or local)
- Existing User, Task, ToolInvocationLog tables from previous features
- Existing MCP tools (add_task, list_tasks, complete_task, update_task, delete_task)
- OpenAI API key with access to Assistants API
- JWT authentication infrastructure (from feature 001)
- Environment variables configured (see `.env.example`)

## Installation

### 1. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

**New dependencies for AI Agent**:
- `openai>=1.50.0` - OpenAI Assistants API
- Existing dependencies already installed (FastAPI, SQLModel, MCP SDK, JWT)

### 2. Configure Environment

Create or update `.env` file in `backend/` directory:

```bash
# Database (existing)
DATABASE_URL=postgresql://user:password@host:5432/dbname

# JWT (existing)
JWT_SECRET=your-secret-key-here

# OpenAI API (NEW)
OPENAI_API_KEY=sk-proj-...  # Your OpenAI API key

# Debug (optional)
DEBUG=false
```

**IMPORTANT**: Never commit `.env` file to version control. Use `.env.example` for template.

### 3. Initialize Database

Run migration to create conversation tables:

```bash
python -m src.migrations.create_conversation_tables
```

**Expected output**:
```
[SUCCESS] Creating conversation tables...
[SUCCESS] Created 'conversation' table
[SUCCESS] Created 'message' table
[SUCCESS] Created 'tool_call' table
[SUCCESS] Migration complete!
```

### 4. Verify Existing Tables

Ensure User and Task tables exist (from previous features):

```bash
python -c "from src.database.engine import engine; from sqlmodel import SQLModel; from src.models.user import User; from src.models.task import Task; from src.models.conversation import Conversation; from src.models.message import Message; from src.models.tool_call import ToolCall; SQLModel.metadata.create_all(engine); print('[SUCCESS] All tables verified')"
```

## Running the Chat Server

### Start FastAPI Server

```bash
cd backend
uvicorn src.main:app --reload
```

**Expected output**:
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete.
```

The chat endpoint will be available at: `POST http://localhost:8000/api/{user_id}/chat`

## Testing the Chat Endpoint

### Method 1: cURL

**First message (new conversation)**:
```bash
curl -X POST http://localhost:8000/api/a1b2c3d4-e5f6-7890-abcd-ef1234567890/chat \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -d '{
    "message": "Show me my tasks"
  }'
```

**Expected response**:
```json
{
  "response": "You have 3 tasks: Buy groceries, Complete homework, Call mom",
  "conversation_id": "f47ac10b-58cc-4372-a567-0e02b2c3d479",
  "tool_calls": [
    {
      "tool_call_id": "call_abc123",
      "tool_name": "list_tasks",
      "parameters": {},
      "result": {
        "success": true,
        "data": {
          "tasks": [...]
        }
      }
    }
  ]
}
```

**Follow-up message (existing conversation)**:
```bash
curl -X POST http://localhost:8000/api/a1b2c3d4-e5f6-7890-abcd-ef1234567890/chat \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -d '{
    "message": "Mark the grocery task as complete",
    "conversation_id": "f47ac10b-58cc-4372-a567-0e02b2c3d479"
  }'
```

### Method 2: Python Test Script

Create test script `backend/test_chat.py`:

```python
import requests
import uuid

# Configuration
BASE_URL = "http://localhost:8000"
USER_ID = "a1b2c3d4-e5f6-7890-abcd-ef1234567890"  # Replace with actual user ID
JWT_TOKEN = "your.jwt.token.here"  # Replace with actual JWT token

headers = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {JWT_TOKEN}"
}

# Test 1: New conversation
print("Test 1: Creating new conversation...")
response = requests.post(
    f"{BASE_URL}/api/{USER_ID}/chat",
    json={"message": "Show me my tasks"},
    headers=headers
)

print(f"Status: {response.status_code}")
print(f"Response: {response.json()}")

if response.status_code == 200:
    data = response.json()
    conversation_id = data["conversation_id"]
    print(f"Conversation ID: {conversation_id}")

    # Test 2: Follow-up message
    print("\nTest 2: Sending follow-up message...")
    response2 = requests.post(
        f"{BASE_URL}/api/{USER_ID}/chat",
        json={
            "message": "Add a task to buy groceries",
            "conversation_id": conversation_id
        },
        headers=headers
    )

    print(f"Status: {response2.status_code}")
    print(f"Response: {response2.json()}")
```

Run test:
```bash
python test_chat.py
```

### Method 3: Integration Tests

Run pytest integration tests:

```bash
cd backend
pytest tests/api/test_chat.py -v
```

**Expected output**:
```
tests/api/test_chat.py::test_new_conversation PASSED
tests/api/test_chat.py::test_existing_conversation PASSED
tests/api/test_chat.py::test_tool_invocation PASSED
tests/api/test_chat.py::test_jwt_validation PASSED
tests/api/test_chat.py::test_user_isolation PASSED
======================== 5 passed in 8.42s ========================
```

## Common Issues and Troubleshooting

### Issue: "Module 'openai' not found"

**Solution**: Install OpenAI SDK
```bash
pip install openai>=1.50.0
```

### Issue: "Table 'conversation' does not exist"

**Solution**: Run migration
```bash
python -m src.migrations.create_conversation_tables
```

### Issue: "Invalid API key" (OpenAI error)

**Solution**: Verify OPENAI_API_KEY in `.env` file
```bash
echo $OPENAI_API_KEY
```

Test connection:
```bash
python -c "from openai import OpenAI; client = OpenAI(); print('[SUCCESS] OpenAI API connection OK')"
```

### Issue: "User not found" errors

**Solution**: Create a test user first via FastAPI auth endpoint:
```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email": "test@example.com", "password": "testpass123"}'
```

Use the returned user_id in chat requests.

### Issue: "Conversation not found"

**Solution**: Verify conversation_id exists and belongs to the user:
```bash
python -c "from sqlmodel import Session, select; from src.database.engine import engine; from src.models.conversation import Conversation; session = Session(engine); convs = session.exec(select(Conversation).where(Conversation.user_id == uuid.UUID('YOUR-USER-ID'))).all(); print([c.id for c in convs])"
```

### Issue: "Tool call failed" errors

**Solution**: Verify MCP tools are accessible:
```bash
python -c "from src.mcp.tools.list_tasks import list_tasks; print('[SUCCESS] MCP tools accessible')"
```

Check ToolInvocationLog table for detailed error messages.

### Issue: "Rate limit exceeded" (OpenAI error)

**Solution**: OpenAI API has rate limits. Wait a few seconds and retry, or upgrade your OpenAI plan.

### Issue: "JWT validation failed"

**Solution**: Verify JWT token is valid and not expired:
```bash
python -c "from jose import jwt; token = 'your.jwt.token'; print(jwt.decode(token, options={'verify_signature': False}))"
```

## Verification Checklist

Before considering the chat system ready, verify:

- [ ] Chat endpoint starts without errors
- [ ] OpenAI Assistant can be created and configured
- [ ] New conversations are created in database
- [ ] Messages are persisted with correct roles (user/assistant/tool)
- [ ] Tool calls are recorded in ToolCalls table
- [ ] Conversation context persists across requests
- [ ] JWT authentication is enforced
- [ ] User isolation is enforced (users cannot access other users' conversations)
- [ ] Agent correctly invokes MCP tools based on user intent
- [ ] Error handling works for invalid inputs, missing JWT, tool failures

## Architecture Overview

```
User Request (JWT + message)
         ↓
FastAPI POST /api/{user_id}/chat
         ↓
JWT Validation → Extract user_id
         ↓
Conversation Service
         ↓
┌─────────────────────────────────────┐
│  Local PostgreSQL Database          │
│  - Conversations (user_id scoped)   │
│  - Messages (history)               │
│  - ToolCalls (audit trail)          │
└─────────────────────────────────────┘
         ↓
OpenAI Assistant (thread)
         ↓
Function Calling
         ↓
MCP Tool Adapter (inject user_id)
         ↓
MCP Tools (add_task, list_tasks, etc.)
         ↓
Tool Results → OpenAI Thread → Response
         ↓
Save to Local DB → Return to User
```

## Next Steps

After successful chat system setup:

1. **Monitor OpenAI API Usage**: Check token usage and costs
2. **Optimize Prompt**: Fine-tune assistant instructions for better tool selection
3. **Add Streaming**: Implement real-time streaming responses (future enhancement)
4. **Scale**: Deploy multiple FastAPI instances behind load balancer
5. **Analytics**: Add conversation analytics and insights

## Development Workflow

### Adding New Tools to Agent

1. Register tool in `backend/src/agents/tools/mcp_adapter.py`:
```python
MCPToolRegistry.register("new_tool", new_tool_function, tool_schema)
```

2. Update OpenAI Assistant with new tool schema:
```python
client.beta.assistants.update(
    assistant_id=assistant.id,
    tools=[...all_tools]
)
```

3. Add tests for new tool invocation

### Debugging Tips

**Enable debug logging**:
```bash
export DEBUG=true
uvicorn src.main:app --reload
```

**Check conversation state**:
```bash
python -c "from sqlmodel import Session, select; from src.database.engine import engine; from src.models.conversation import Conversation; from src.models.message import Message; session = Session(engine); conv = session.get(Conversation, uuid.UUID('CONV-ID')); msgs = session.exec(select(Message).where(Message.conversation_id == conv.id)).all(); print([(m.role, m.content[:50]) for m in msgs])"
```

**View tool calls**:
```bash
python -c "from sqlmodel import Session, select; from src.database.engine import engine; from src.models.tool_call import ToolCall; session = Session(engine); calls = session.exec(select(ToolCall).where(ToolCall.message_id == uuid.UUID('MSG-ID'))).all(); print([(c.tool_name, c.result) for c in calls])"
```

## Architecture Reference

**Directory Structure**:
```
backend/
├── src/
│   ├── models/
│   │   ├── conversation.py          # NEW: Conversation entity
│   │   ├── message.py               # NEW: Message entity
│   │   └── tool_call.py             # NEW: ToolCall entity
│   ├── api/
│   │   └── chat.py                  # NEW: Chat endpoint
│   ├── agents/
│   │   ├── task_agent.py            # NEW: OpenAI agent config
│   │   └── tools/
│   │       └── mcp_adapter.py       # NEW: MCP tool wrapper
│   ├── services/
│   │   ├── conversation_service.py  # NEW: Conversation logic
│   │   └── message_service.py       # NEW: Message history
│   └── schemas/
│       └── chat.py                  # NEW: Request/response schemas
├── tests/
│   ├── api/
│   │   └── test_chat.py             # NEW: Chat endpoint tests
│   └── agents/
│       ├── test_task_agent.py       # NEW: Agent tests
│       └── test_mcp_adapter.py      # NEW: Adapter tests
└── migrations/
    └── create_conversation_tables.py # NEW: Migration script
```

## Support

For issues or questions:
1. Check this quickstart's troubleshooting section
2. Review spec.md for requirements
3. Review contracts/chat-api.yaml for API contract
4. Check ToolCalls table for audit trail
5. Review OpenAI dashboard for assistant logs

## Success Criteria Validation

Verify all success criteria from spec.md:

- ✅ **SC-001**: Agent correctly invokes MCP tools
- ✅ **SC-002**: Conversation context persists across requests
- ✅ **SC-003**: No server-side state retained (stateless)
- ✅ **SC-004**: Tool calls and responses recorded
- ✅ **SC-005**: Chat endpoint responds within 10 seconds (95th percentile)
- ✅ **SC-006**: 100 concurrent users supported
- ✅ **SC-007**: 90% success rate on first try (agent understanding)
- ✅ **SC-008**: Zero cross-user data leakage

Once all validation passes, the AI Agent & Chat Orchestration system is ready for production!
