# Data Model: AI Agent & Chat Orchestration

**Feature**: 005-ai-agent-chat
**Date**: 2025-02-08
**Purpose**: Define database entities for conversation persistence and audit trail

## Entity Overview

This feature introduces **3 new entities** to support chat orchestration:
1. **Conversation** - Chat session belonging to a user
2. **Message** - Individual message in a conversation (user/assistant/tool)
3. **ToolCall** - MCP tool invocation triggered by AI agent

These entities integrate with existing entities (User, Task, ToolInvocationLog).

---

## Entity Definitions

### 1. Conversation

**Purpose**: Represents a chat session between a user and the AI agent.

**Attributes**:
- `id` (UUID, PK): Unique conversation identifier
- `user_id` (UUID, FK): Reference to User entity (owner of conversation)
- `openai_thread_id` (string, optional): OpenAI thread ID for API integration
- `created_at` (datetime): Timestamp when conversation was created
- `updated_at` (datetime): Timestamp of last activity in conversation

**Relationships**:
- Belongs to: User (many-to-one)
- Has many: Message (one-to-many)
- Has many: ToolCall (one-to-many, through messages)

**Validation Rules**:
- `user_id` must reference an existing User (foreign key constraint)
- `openai_thread_id` is nullable (set when first OpenAI API call made)
- Each user can have multiple conversations
- Conversations are not shared between users (strict isolation)

**Indexes**:
- Primary key: `id`
- Foreign key: `user_id` (for user's conversations lookup)
- Lookup: `openai_thread_id` (for fast OpenAI thread retrieval)
- Composite: `(user_id, created_at)` (for user's conversation history)

**State Transitions**: None (conversation is a passive container)

**Example**:
```json
{
  "id": "f47ac10b-58cc-4372-a567-0e02b2c3d479",
  "user_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "openai_thread_id": "thread_abc123xyz",
  "created_at": "2025-02-08T10:30:00Z",
  "updated_at": "2025-02-08T11:45:00Z"
}
```

---

### 2. Message

**Purpose**: Represents a single exchange in a conversation (user message, assistant response, or tool call).

**Attributes**:
- `id` (UUID, PK): Unique message identifier
- `conversation_id` (UUID, FK): Reference to Conversation entity
- `role` (enum): Message role - "user", "assistant", "tool"
- `content` (text): Message content (text for user/assistant, JSON for tool)
- `created_at` (datetime): Timestamp when message was created
- `openai_message_id` (string, optional): OpenAI message ID for API integration

**Relationships**:
- Belongs to: Conversation (many-to-one)
- Has many: ToolCall (one-to-many, for role="tool" messages)

**Validation Rules**:
- `conversation_id` must reference an existing Conversation
- `role` must be one of: "user", "assistant", "tool"
- `content` cannot be empty (minimum 1 character)
- `content` for role="tool" contains JSON string of tool call/result
- `openai_message_id` is nullable (only set for messages synced with OpenAI)

**Indexes**:
- Primary key: `id`
- Foreign key: `conversation_id` (for message history lookup)
- Lookup: `openai_message_id` (for OpenAI sync)
- Composite: `(conversation_id, created_at)` (for chronological history)

**State Transitions**: None (messages are immutable once created)

**Example**:
```json
{
  "id": "f47ac10b-58cc-4372-a567-0e02b2c3d479",
  "conversation_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "role": "user",
  "content": "Show me my tasks",
  "created_at": "2025-02-08T10:30:00Z",
  "openai_message_id": "msg_xyz789"
}
```

---

### 3. ToolCall

**Purpose**: Represents an MCP tool invocation triggered by the AI agent, stored for audit trail.

**Attributes**:
- `id` (UUID, PK): Unique tool call identifier
- `message_id` (UUID, FK): Reference to Message entity (assistant message that triggered the tool call)
- `tool_name` (string): Name of the MCP tool called (e.g., "add_task", "list_tasks")
- `parameters` (JSON): Parameters passed to the tool
- `result` (JSON, optional): Result returned from the tool
- `execution_duration_ms` (integer, optional): Tool execution time in milliseconds
- `created_at` (datetime): Timestamp when tool was called

**Relationships**:
- Belongs to: Message (many-to-one)
- Belongs to: Conversation (through message)
- Belongs to: User (through conversation)

**Validation Rules**:
- `message_id` must reference an existing Message with role="assistant" or role="tool"
- `tool_name` must be one of the 5 MCP tools: "add_task", "list_tasks", "complete_task", "update_task", "delete_task"
- `parameters` is a valid JSON object
- `result` is a valid JSON object (when tool succeeded)
- `execution_duration_ms` is a non-negative integer

**Indexes**:
- Primary key: `id`
- Foreign key: `message_id` (for tool call lookup by message)
- Lookup: `tool_name` (for finding all calls to a specific tool)
- Composite: `(message_id, tool_name)` (for tool calls in a message)

**State Transitions**: None (tool calls are immutable once created)

**Example**:
```json
{
  "id": "f47ac10b-58cc-4372-a567-0e02b2c3d479",
  "message_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "tool_name": "add_task",
  "parameters": {
    "user_id": "abc-123",
    "title": "Buy groceries",
    "description": "Milk, eggs, bread"
  },
  "result": {
    "success": true,
    "data": {
      "task_id": "xyz-789",
      "title": "Buy groceries"
    }
  },
  "execution_duration_ms": 145,
  "created_at": "2025-02-08T10:30:05Z"
}
```

---

## Entity Relationship Diagram

```
User (existing)
    ↓ 1:N
Conversation (new)
    ↓ 1:N
Message (new)
    ↓ 1:N
ToolCall (new)

ToolInvocationLog (existing)
    (separate audit log at MCP layer)
```

**Key Points**:
- One User has many Conversations
- One Conversation has many Messages
- One Message (assistant type) can have many ToolCalls
- ToolCall duplicates ToolInvocationLog info at conversation layer for audit trail

---

## Integration with Existing Entities

### User Entity (Existing)

**Relationship**: One-to-many with Conversation

**Query Pattern**:
```sql
-- Get all conversations for a user
SELECT * FROM conversation WHERE user_id = ?;

-- Get conversation count for a user
SELECT COUNT(*) FROM conversation WHERE user_id = ?;
```

---

## Migration Strategy

### Phase 1: Create Tables

**Migration Script**: `migrations/create_conversation_tables.py`

1. Create `conversation` table
2. Create `message` table
3. Create `tool_call` table
4. Create foreign key constraints
5. Create indexes for performance

### Phase 2: Update Existing Code

No changes required to existing entities (User, Task, ToolInvocationLog).

---

## Data Access Patterns

### Creating a New Conversation

```python
from src.models.conversation import Conversation
from src.models.message import Message
import uuid
from datetime import datetime

# Create conversation
conversation = Conversation(
    id=uuid.uuid4(),
    user_id=user_uuid,
    openai_thread_id=None,  # Set later on first OpenAI call
    created_at=datetime.utcnow(),
    updated_at=datetime.utcnow()
)
session.add(conversation)
session.commit()
```

### Adding a User Message

```python
# Create message
message = Message(
    id=uuid.uuid4(),
    conversation_id=conversation.id,
    role="user",
    content=user_message_text,
    created_at=datetime.utcnow(),
    openai_message_id=None
)
session.add(message)
conversation.updated_at = datetime.utcnow()
session.commit()
```

### Recording a Tool Call

```python
from src.models.tool_call import ToolCall

# Create tool call record
tool_call = ToolCall(
    id=uuid.uuid4(),
    message_id=assistant_message.id,
    tool_name="add_task",
    parameters={
        "user_id": str(user_uuid),
        "title": "Buy groceries",
        "description": "Milk, eggs"
    },
    result=mcp_tool_result,  # From add_task() response
    execution_duration_ms=150,
    created_at=datetime.utcnow()
)
session.add(tool_call)
session.commit()
```

### Fetching Conversation History

```python
from sqlmodel import select

# Fetch messages for a conversation (chronological)
messages = session.exec(
    select(Message)
    .where(Message.conversation_id == conversation_id)
    .order_by(Message.created_at)
).all()

# Fetch tool calls for a message
tool_calls = session.exec(
    select(ToolCall)
    .where(ToolCall.message_id == message_id)
).all()
```

---

## Performance Considerations

### Index Strategy

**High-frequency queries**:
1. Get user's conversations: `user_id` index
2. Get conversation history: `conversation_id, created_at` composite index
3. Get tool calls by message: `message_id` index

**Database optimization**:
- Use `VARCHAR(255)` for `openai_thread_id` and `openai_message_id`
- JSON columns for `parameters` and `result` (PostgreSQL JSONB)
- Consider partitioning `message` table by `created_at` if scale > 1M messages

### Query Performance

**Target**:
- Conversation history retrieval: < 500ms (for 50 messages)
- Tool call lookup: < 100ms
- Conversation creation: < 200ms

---

## Security & Privacy

### User Isolation

**Database-level enforcement**:
- All queries filter by `user_id`
- Foreign key constraints prevent cross-user data access
- No direct access to other users' conversations

**SQL Injection Prevention**:
- Use SQLModel parameterized queries
- Never concatenate user input into SQL

### PII Considerations

**Data stored**:
- User messages (may contain personal information)
- Tool call parameters (task titles, descriptions)
- No PII in `openai_thread_id` or `openai_message_id`

**Retention**:
- Not specified in scope (assumed indefinite)
- Future consideration: conversation archival/deletion policy

---

## Testing Strategy

### Unit Tests

- Model validation (required fields, constraints)
- Relationship integrity (foreign keys)
- Index usage (query performance)

### Integration Tests

- Create conversation and verify database persistence
- Add messages and verify chronological order
- Record tool calls and verify JSON serialization
- Fetch conversation history with joins

### Test Fixtures

```python
@pytest.fixture
def test_conversation(test_db):
    conversation = Conversation(
        id=uuid.uuid4(),
        user_id=test_user.id,
        openai_thread_id=None,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )
    session.add(conversation)
    session.commit()
    return conversation
```

---

**Data Model Status**: ✅ Ready for implementation
