# Frontend API Contract Reference

**Feature**: ChatKit Frontend for Todo AI Chatbot
**Date**: 2026-02-08
**Status**: Final

## Overview

This document serves as a reference to the backend API contract. The frontend will integrate with the existing FastAPI backend endpoint defined in Feature 005.

## Backend Contract

**Source**: [Feature 005 - AI Agent & Chat Orchestration](../../005-ai-agent-chat/contracts/chat-api.yaml)

### Endpoint

```
POST /api/{user_id}/chat
```

### Request Headers

```http
Authorization: Bearer {jwt_token}
Content-Type: application/json
```

### Request Body

```json
{
  "message": "Show me my tasks",
  "conversation_id": null
}
```

**Fields**:
- `message` (string, required): User's message content (1-5000 characters)
- `conversation_id` (string | null, optional): Conversation identifier for existing conversations

### Success Response (200 OK)

```json
{
  "response": "Here are your tasks: ...",
  "conversation_id": "uuid",
  "tool_calls": [
    {
      "tool_call_id": "call_abc123",
      "tool_name": "list_tasks",
      "parameters": {"status_filter": "all"},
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

**Fields**:
- `response` (string): Agent's text response to user
- `conversation_id` (string): Conversation identifier (new or existing)
- `tool_calls` (array): List of tool invocations (may be empty)
  - `tool_call_id` (string): Unique tool call identifier
  - `tool_name` (string): Name of invoked tool
  - `parameters` (object): Parameters passed to tool
  - `result` (object): Tool execution result

### Error Responses

#### 401 Unauthorized

```json
{
  "detail": "Invalid or expired token"
}
```

#### 403 Forbidden

```json
{
  "detail": "User ID mismatch: you can only access your own conversations"
}
```

#### 400 Bad Request

```json
{
  "detail": "Message cannot be empty"
}
```

#### 429 Too Many Requests

```json
{
  "detail": "OpenAI API rate limit exceeded. Please try again in a few moments."
}
```

#### 500 Internal Server Error

```json
{
  "detail": "An unexpected error occurred: ..."
}
```

#### 503 Service Unavailable

```json
{
  "detail": "OpenAI API service is temporarily unavailable. Please try again later."
}
```

## Frontend Integration

### Next.js API Route Proxy

The frontend will create a Next.js API route at `/api/chat/proxy` that:

1. Receives request from Vercel AI SDK `useChat` hook
2. Validates JWT token on server-side
3. Extracts user_id from JWT
4. Calls FastAPI backend with JWT in Authorization header
5. Returns response to `useChat` hook

**Request Flow**:

```
Frontend (useChat)
  │
  ├─► POST /api/chat/proxy
  │     │
  │     ├─► Validate JWT
  │     ├─► Extract user_id
  │     ├─► POST http://localhost:8000/api/{user_id}/chat
  │     │     │
  │     │     ├─► Headers: Authorization: Bearer {jwt}
  │     │     ├─► Body: {message, conversation_id}
  │     │     │
  │     │     └─► Response: {response, conversation_id, tool_calls}
  │     │
  │     └─► Return to useChat
  │
  └─► Update UI
```

## TypeScript Types

### Request Type

```typescript
interface ChatRequest {
  message: string;
  conversation_id?: string | null;
}
```

### Response Type

```typescript
interface ChatResponse {
  response: string;
  conversation_id: string;
  tool_calls: ToolCallInfo[];
}

interface ToolCallInfo {
  tool_call_id: string;
  tool_name: string;
  parameters: Record<string, unknown>;
  result: unknown;
}
```

### Error Type

```typescript
interface ChatErrorResponse {
  detail: string;
}
```

## Environment Variables

### Backend URL

```bash
# Development
NEXT_PUBLIC_BACKEND_URL=http://localhost:8000

# Production
NEXT_PUBLIC_BACKEND_URL=https://api.todoai.com
```

### Usage in Code

```typescript
const BACKEND_URL = process.env.NEXT_PUBLIC_BACKEND_URL || 'http://localhost:8000';
```

## Testing

### Manual Testing with cURL

```bash
# 1. Get JWT token (login)
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "password"}'

# 2. Send chat message
curl -X POST http://localhost:8000/api/{user_id}/chat \
  -H "Authorization: Bearer {jwt_token}" \
  -H "Content-Type: application/json" \
  -d '{"message": "Show me my tasks", "conversation_id": null}'
```

### Frontend Testing

1. Start frontend: `npm run dev` (http://localhost:3000)
2. Navigate to `/chat` page
3. Send message: "Show me my tasks"
4. Verify response displays with task list
5. Check tool_calls displayed below response

## References

- **Backend Spec**: [specs/005-ai-agent-chat/spec.md](../../005-ai-agent-chat/spec.md)
- **Backend Contract**: [specs/005-ai-agent-chat/contracts/chat-api.yaml](../../005-ai-agent-chat/contracts/chat-api.yaml)
- **Backend Implementation**: `backend/src/api/chat.py`

---

**Status**: ✅ COMPLETE - API contract reference documented
