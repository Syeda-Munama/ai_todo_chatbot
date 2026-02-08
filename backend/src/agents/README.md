# AI Agent & Chat Orchestration

This directory contains the OpenAI agent orchestration for task management chat functionality.

## Overview

The AI Agent system uses the OpenAI Assistants API to enable conversational task management through natural language. Users can chat with the agent to create, list, complete, update, and delete tasks.

## Architecture

```
src/agents/
├── task_agent.py      # OpenAI agent orchestration
└── tools/
    └── mcp_adapter.py  # MCP tool integration
```

### Components

1. **Task Agent** (`task_agent.py`)
   - Creates and configures OpenAI Assistant with MCP tools
   - Manages OpenAI threads for conversation context
   - Executes agent runs and handles tool calls
   - Saves messages and tool calls to database

2. **MCP Tool Adapter** (`tools/mcp_adapter.py`)
   - Registry of MCP tools exposed to OpenAI Assistant
   - Converts MCP tools to OpenAI function format
   - Executes tools with user_id injection (security critical!)
   - Formats errors for user-friendly messages

## Setup

### Prerequisites

1. **OpenAI API Key**: Set your OpenAI API key in `.env`:
   ```
   OPENAI_API_KEY=sk-proj-your-openai-api-key-here
   ```

2. **Database Tables**: Ensure conversation tables exist:
   ```bash
   python backend/migrations/create_conversation_tables.py
   ```

### Tool Registration

MCP tools are automatically registered in `MCPToolRegistry._tools`:

```python
_tools = {
    "add_task": {...},
    "list_tasks": {...},
    "complete_task": {...},
    "update_task": {...},
    "delete_task": {...}
}
```

To add a new tool:

1. Implement the MCP tool in `src/mcp/tools/`
2. Add it to the registry in `mcp_adapter.py`:
   ```python
   "new_tool": {
       "func": new_tool_function,
       "schema": {...}  # JSON Schema for parameters
   }
   ```

## Usage

### Chat Endpoint

Send chat messages to `POST /api/{user_id}/chat`:

```bash
curl -X POST "http://localhost:8000/api/{user_id}/chat" \
  -H "Authorization: Bearer {jwt_token}" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Add a task: Buy groceries",
    "conversation_id": null
  }'
```

**Response:**
```json
{
  "response": "I've created a task called 'Buy groceries' for you.",
  "conversation_id": "uuid",
  "tool_calls": [
    {
      "tool_call_id": "call_abc123",
      "tool_name": "add_task",
      "parameters": {"title": "Buy groceries"},
      "result": {"success": true, "data": {...}}
    }
  ]
}
```

### Multi-Turn Conversations

To continue a conversation, include the `conversation_id` from the previous response:

```bash
curl -X POST "http://localhost:8000/api/{user_id}/chat" \
  -H "Authorization: Bearer {jwt_token}" \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Add description: Milk, eggs, bread",
    "conversation_id": "uuid-from-first-response"
  }'
```

## Security

### User Isolation

**CRITICAL**: The system uses JWT user_id injection to prevent cross-user data access:

1. User ID is extracted from JWT token (not from request body)
2. User ID is injected into tool calls by `MCPToolRegistry.execute()`
3. Tools NEVER trust user_id from agent arguments

### Input Sanitization

User messages are sanitized to prevent prompt injection:
- System instruction patterns are removed
- Script tags and dangerous patterns are blocked
- Message length is limited to 5000 characters

## Troubleshooting

### OpenAI API Errors

**Rate Limit (429)**
```
Error: OpenAI API rate limit exceeded
Solution: Wait a few moments and retry
```

**Service Unavailable (503)**
```
Error: OpenAI API service temporarily unavailable
Solution: Check OpenAI status page and retry later
```

### Tool Execution Errors

**Task Not Found**
```
Error: Task with ID {task_id} not found
Solution: Verify task exists with list_tasks
```

**Validation Error**
```
Error: Invalid input: ...
Solution: Check input parameters match tool schema
```

### Database Errors

**Conversation Not Found**
```
Error: Conversation not found or access denied
Solution: Verify conversation_id belongs to your user
```

### Health Check

Check system health:
```bash
curl http://localhost:8000/api/health
```

**Response:**
```json
{
  "status": "healthy",
  "components": {
    "database": {"status": "healthy"},
    "openai_api": {"status": "healthy"}
  }
}
```

## Development

### Running Tests

```bash
# Run chat API tests
pytest backend/tests/api/test_chat.py -v

# Run conversation context tests
pytest backend/tests/api/test_conversation_context.py -v

# Run error handling tests
pytest backend/tests/api/test_error_handling.py -v

# Run all tests
pytest backend/tests/ -v
```

### Logging

Logs are configured for:
- Conversation lifecycle events (create, retrieve)
- Tool execution (start, success, failure)
- Errors and warnings

View logs:
```bash
# If using uvicorn
# Logs are printed to console

# If using file logging
tail -f backend/logs/app.log
```

## Performance Considerations

1. **Conversation History Limit**: Maximum 100 messages per conversation to prevent OpenAI context window overflow
2. **Tool Timeout**: MCP tools have 30-second timeout to prevent hanging
3. **Database Indexes**: Ensure indexes exist on `conversation.user_id` and `message.conversation_id`

## Future Enhancements

- Streaming responses for real-time chat
- Conversation export/import
- Multi-language support
- Custom agent instructions per user
- Tool usage analytics

## References

- [OpenAI Assistants API](https://platform.openai.com/docs/assistants/overview)
- [MCP Specification](https://modelcontextprotocol.io/)
- [Feature Spec](../../../specs/005-ai-agent-chat/spec.md)
- [Implementation Plan](../../../specs/005-ai-agent-chat/plan.md)
