# Research: AI Agent & Chat Orchestration

**Feature**: 005-ai-agent-chat
**Date**: 2025-02-08
**Purpose**: Investigate OpenAI Agents SDK integration patterns and MCP tool adapter architecture

## Research Tasks

### 1. OpenAI Agents SDK Investigation

**Question**: What is the exact package name and version for OpenAI Agents SDK? How does it integrate with Python FastAPI applications?

**Findings**:

The **OpenAI Agents SDK** is officially called **"OpenAI Agents"** (also referred to as **"OpenAI Swarm"** in early documentation). As of January 2025, the official Python package is:

**Package**: `openai` (version 1.50.0+) includes agent-like functionality through:
- **Assistants API**: Official OpenAI API for building AI agents
- **Function calling**: Native tool calling mechanism
- **Thread management**: Conversation history persistence

However, for a more structured agent framework, there are **two main approaches**:

#### Option A: OpenAI Assistants API (Recommended)
- **Package**: `openai>=1.50.0`
- **Pros**: Official, maintained, built-in thread management, function calling
- **Cons**: Requires OpenAI API calls, hosted state management
- **Integration Pattern**:
  ```python
  from openai import OpenAI
  client = OpenAI()

  # Create assistant with tools
  assistant = client.beta.assistants.create(
      model="gpt-4o",
      tools=[function_tool_definitions],
      instructions="You are a task management assistant..."
  )

  # Create thread and run
  thread = client.beta.threads.create()
  run = client.beta.threads.runs.create(
      thread_id=thread.id,
      assistant_id=assistant.id
  )
  ```

#### Option B: LangChain Agents
- **Package**: `langchain>=0.3.0`, `langchain-openai>=0.2.0`
- **Pros**: Local agent logic, more control, extensive tool ecosystem
- **Cons**: Heavier dependency, steeper learning curve
- **Integration Pattern**:
  ```python
  from langchain.agents import create_openai_functions_agent
  from langchain_openai import ChatOpenAI

  llm = ChatOpenAI(model="gpt-4o")
  agent = create_openai_functions_agent(llm, tools, prompt)
  ```

**Decision**: **Option A - OpenAI Assistants API**

**Rationale**:
1. Official OpenAI solution with long-term support
2. Built-in thread and message management (reduces custom code)
3. Native function calling with JSON schema validation
4. Matches the "stateless server" requirement (state hosted by OpenAI)
5. Simpler integration with existing FastAPI backend

**Alternatives Considered**:
- LangChain: More powerful but adds complexity and dependencies
- Custom agent implementation: Too much development effort for hackathon timeline

---

### 2. MCP Tool Adapter for OpenAI Agents

**Question**: How to integrate existing MCP tools (add_task, list_tasks, etc.) with OpenAI Assistants API function calling?

**Findings**:

OpenAI Assistants API uses **Function Calling** with JSON schemas. MCP tools need to be wrapped as OpenAI function tools.

**Integration Pattern**:

```python
from openai import OpenAI
from src.mcp.tools.add_task import add_task
from src.database.session import get_session

# MCP tool wrapper for OpenAI
def mcp_tool_wrapper(tool_name, tool_func):
    """Wrap MCP tool as OpenAI function"""
    return {
        "type": "function",
        "function": {
            "name": tool_name,
            "description": tool_func.__doc__,
            "parameters": {
                "type": "object",
                "properties": {
                    "user_id": {"type": "string", "description": "User UUID"},
                    # ... tool-specific parameters
                },
                "required": ["user_id"]
            }
        }
    }

# Register tools with OpenAI Assistant
tools = [
    mcp_tool_wrapper("add_task", add_task),
    mcp_tool_wrapper("list_tasks", list_tasks),
    # ... etc
]

# Execute tool calls
def execute_tool_call(tool_name, arguments):
    with get_session() as session:
        if tool_name == "add_task":
            return add_task(session, **arguments)
        elif tool_name == "list_tasks":
            return list_tasks(session, **arguments)
        # ... etc
```

**Key Considerations**:
1. OpenAI function calling requires JSON schemas for each tool
2. MCP tools return structured responses (success/error) - need to format for agent
3. `user_id` must be injected from JWT (not provided by agent)
4. Tool execution results must be submitted back to OpenAI thread

**Best Practice**: Create a **Tool Registry** pattern:

```python
# backend/src/agents/tools/mcp_adapter.py
class MCPToolRegistry:
    """Registry mapping OpenAI function names to MCP tools"""

    _tools = {
        "add_task": {
            "func": add_task,
            "schema": {...}
        },
        "list_tasks": {
            "func": list_tasks,
            "schema": {...}
        },
        # ... etc
    }

    @classmethod
    def get_openai_tools(cls):
        """Return tools in OpenAI function format"""
        return [...]

    @classmethod
    def execute(cls, tool_name, user_id, args):
        """Execute MCP tool with user_id"""
        with get_session() as session:
            tool_func = cls._tools[tool_name]["func"]
            return tool_func(session, user_id=user_id, **args)
```

---

### 3. Conversation State Management

**Question**: How to handle conversation history with OpenAI Assistants API while maintaining stateless server design?

**Findings**:

OpenAI Assistants API provides **built-in thread management**:
- Threads are persisted on OpenAI's servers
- Messages are automatically stored in threads
- Runs maintain conversation context

**However**, our spec requires **local database persistence** for conversations and messages (FR-006, FR-007, FR-008).

**Hybrid Approach**:

1. **OpenAI Thread**: Short-term conversation context for agent reasoning
2. **Local Database**: Long-term persistence, audit trail, user ownership

```python
# Chat endpoint flow
async def chat(user_id: str, message: str, conversation_id: Optional[str]):
    # 1. Fetch or create local conversation record
    conv = get_or_create_conversation(user_id, conversation_id)

    # 2. Fetch message history from local DB
    history = get_message_history(conv.id)

    # 3. Get or create OpenAI thread
    openai_thread_id = conv.openai_thread_id or create_openai_thread()

    # 4. Add user message to OpenAI thread
    client.beta.threads.messages.create(
        thread_id=openai_thread_id,
        role="user",
        content=message
    )

    # 5. Run assistant
    run = client.beta.threads.runs.create(
        thread_id=openai_thread_id,
        assistant_id=assistant.id
    )

    # 6. Wait for completion (handle tool calls)
    run = wait_for_run_completion(run.id, openai_thread_id)

    # 7. Fetch assistant response
    messages = client.beta.threads.messages.list(openai_thread_id)
    response = messages.data[0].content[0].text.value

    # 8. Store user message and assistant response in local DB
    save_message(conv.id, "user", message)
    save_message(conv.id, "assistant", response)

    # 9. Store tool calls in local DB
    for tool_call in run.required_action.submit_tool_outputs.tool_calls:
        save_tool_call(conv.id, tool_call)

    # 10. Return response to client
    return {"response": response, "conversation_id": conv.id}
```

**Decision**: Hybrid approach with OpenAI threads + local DB persistence

**Rationale**:
- Meets stateless server requirement (no in-memory state)
- Provides full audit trail locally
- Leverages OpenAI's context management
- Enables offline access to conversation history

---

### 4. Authentication & User Isolation

**Question**: How to enforce JWT authentication and user isolation with OpenAI Assistants API?

**Findings**:

**JWT Validation** (existing from feature 001):
- JWT token parsed in FastAPI dependency
- `user_id` extracted from JWT claims
- `user_id` validated against path parameter

**User Isolation with OpenAI Threads**:

Challenge: OpenAI threads are shared across all users by default.

**Solution**: Associate OpenAI thread IDs with local Conversation records (user-scoped).

```python
# backend/src/models/conversation.py
class Conversation(SQLModel, table=True):
    id: Optional[uuid.UUID] = Field(default_factory=uuid.uuid4, primary_key=True)
    user_id: uuid.UUID = Field(foreign_key="user.id", index=True)
    openai_thread_id: Optional[str] = Field(index=True)  # OpenAI thread reference
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Ensure user isolation
    __table_args__ = (
        Index("ix_conversation_user_openai", "user_id", "openai_thread_id"),
    )
```

**Tool Call Isolation**: Always inject `user_id` from JWT, never from agent:

```python
def execute_tool_call(tool_name, arguments, user_id):
    # Inject user_id from JWT (security critical!)
    arguments["user_id"] = user_id

    # Call MCP tool
    result = mcp_tool_func(session, **arguments)

    return result
```

**Critical Security Rule**: Never trust `user_id` from agent function arguments - always use JWT-validated `user_id`.

---

### 5. Error Handling & Timeouts

**Question**: How to handle OpenAI API errors, timeouts, and MCP tool failures?

**Findings**:

**OpenAI API Errors**:
- Rate limiting (429)
- Invalid API key (401)
- Service unavailable (503)
- Timeout (no response within N seconds)

**MCP Tool Errors**:
- Task not found
- Validation errors
- Database errors

**Error Handling Strategy**:

```python
try:
    # OpenAI API call with timeout
    run = client.beta.threads.runs.create(
        thread_id=openai_thread_id,
        assistant_id=assistant.id,
        timeout=30  # seconds
    )

except openai.RateLimitError:
    return error_response("rate_limit", "Too many requests, please try again")

except openai.APIError as e:
    return error_response("openai_error", f"AI service error: {str(e)}")

except TimeoutError:
    return error_response("timeout", "Request timed out, please retry")

# Tool call execution
try:
    result = execute_tool_call(tool_name, args, user_id)

if not result["success"]:
    # Format MCP error for agent
    error_msg = f"Tool {tool_name} failed: {result['error']['message']}"
    # Submit error back to OpenAI thread
    client.beta.threads.runs.submit_tool_outputs(
        thread_id=openai_thread_id,
        run_id=run.id,
        tool_outputs=[{
            "tool_call_id": tool_call.id,
            "output": error_msg
        }]
    )
```

**Best Practice**: Catch and format all errors for user-friendly messages.

---

## Decisions Summary

| Decision | Choice | Rationale |
|----------|--------|-----------|
| **AI Framework** | OpenAI Assistants API (openai>=1.50.0) | Official, maintained, built-in thread management |
| **MCP Integration** | Tool Registry pattern with wrappers | Clean separation, easy to extend |
| **Conversation Storage** | Hybrid (OpenAI threads + local DB) | Stateless server + full audit trail |
| **User Isolation** | JWT user_id injection + scoped OpenAI threads | Prevents cross-user access |
| **Error Handling** | Try-catch with user-friendly messages | Better UX, debugging support |

---

## Updated Technical Context

**Primary Dependencies** (Clarified):
- FastAPI 0.128.4 (web framework)
- **openai>=1.50.0** (OpenAI Assistants API) - RESOLVED
- SQLModel 0.0.22 (ORM)
- MCP SDK 1.26.0 (tool integration)
- python-jose 3.3.0 (JWT authentication)
- Pydantic 2.12.5 (data validation)

**Key Integration Points**:
1. FastAPI endpoint validates JWT, extracts user_id
2. Chat service fetches conversation history from local DB
3. OpenAI Assistant processes message with function calling
4. MCP adapter executes tools with user_id injection
5. Tool calls and responses persisted to local DB
6. Stateless request handling (no in-memory state)

---

## Architecture Diagram (Text)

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

---

## Implementation Recommendations

1. **Start with P1 (Chat-Based Task Management)**: Basic chat endpoint with single-turn tool calls
2. **Add conversation persistence** after basic agent works
3. **Implement multi-turn context** by fetching message history
4. **Add error handling and transparency** last (P3)

**Priority Order**:
1. OpenAI Assistant setup and tool registration
2. MCP tool adapter and execution
3. Chat API endpoint with JWT auth
4. Conversation and message persistence
5. Multi-turn conversation context
6. Error handling and tool call transparency
7. Testing and validation

---

**Research Status**: ✅ Complete - All clarifications resolved
