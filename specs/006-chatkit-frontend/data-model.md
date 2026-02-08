# Client-Side Data Model: ChatKit Frontend

**Feature**: ChatKit Frontend for Todo AI Chatbot
**Date**: 2026-02-08
**Status**: Final

## Overview

This document defines the client-side data structures for the chat interface. These are TypeScript interfaces and types used in the React components and custom hooks. No backend database entities are defined here (those are in Feature 005).

## Core Entities

### 1. ChatMessage

Represents a single message in the chat conversation.

**Type**: Interface
**Source**: Vercel AI SDK `useChat` hook + custom extensions

```typescript
interface ChatMessage {
  id: string;                    // Unique message identifier (from Vercel AI SDK)
  role: 'user' | 'assistant';    // Message sender
  content: string;               // Message text content
  createdAt?: Date;             // Timestamp (optional, for display)
  tool_calls?: ToolCallInfo[];  // Tool invocations (assistant messages only)
}
```

**Usage**:
- Displayed in MessageList component
- User messages: right-aligned, different color
- Assistant messages: left-aligned, may include tool_calls

**Validation Rules**:
- `id` must be unique (managed by Vercel AI SDK)
- `role` must be either 'user' or 'assistant'
- `content` must be non-empty string
- `tool_calls` only present for assistant messages

**State Transitions**: None (messages are immutable once created)

---

### 2. ToolCallInfo

Represents information about a tool invocation by the AI agent.

**Type**: Interface
**Source**: Backend API response (Feature 005)

```typescript
interface ToolCallInfo {
  tool_call_id: string;                   // Unique tool call identifier
  tool_name: string;                      // Name of invoked tool (add_task, list_tasks, etc.)
  parameters: Record<string, unknown>;    // Parameters passed to tool
  result: unknown;                        // Tool execution result
}
```

**Usage**:
- Displayed in ToolCallCard component (collapsible)
- Shows transparency of agent actions (FR-014)
- Formatted for user-friendly display

**Tool Names** (from Feature 005 MCP tools):
- `add_task` - Created a new task
- `list_tasks` - Retrieved task list
- `complete_task` - Marked task as completed
- `update_task` - Updated task details
- `delete_task` - Deleted a task

**Validation Rules**:
- `tool_call_id` must be unique string
- `tool_name` must be one of the 5 valid tool names
- `parameters` must be valid JSON object
- `result` contains tool execution result

---

### 3. ChatState

Represents the overall state of the chat interface.

**Type**: Interface (managed by React state)
**Source**: Vercel AI SDK `useChat` hook + custom state

```typescript
interface ChatState {
  messages: ChatMessage[];        // All messages in conversation
  isLoading: boolean;             // Message processing state
  error: Error | null;            // Current error (if any)
  input: string;                  // Current input field value
  conversationId: string | null;  // Conversation identifier (localStorage)
  isSending: boolean;             // Duplicate message prevention (local state)
}
```

**Usage**:
- Managed by ChatContainer component
- `messages`, `isLoading`, `error`, `input` from Vercel AI SDK
- `conversationId` from custom hook (useChatPersistence)
- `isSending` from local useState

**State Transitions**:

```
Initial State:
  messages: []
  isLoading: false
  error: null
  input: ""
  conversationId: null
  isSending: false

User sends message:
  isSending: true
  isLoading: true

Backend response received:
  isLoading: false
  isSending: false
  messages: [...messages, newMessage]
  conversationId: response.conversation_id (if new)

Error occurs:
  isLoading: false
  isSending: false
  error: Error object
```

---

### 4. ChatError

Represents error types and recovery actions for the chat interface.

**Type**: Union type + interface
**Source**: Frontend error handling logic

```typescript
type ChatErrorType =
  | 'network'          // Network connection failed
  | 'empty_message'    // User attempted to send empty message
  | 'auth_failed'      // JWT token invalid or expired (401/403)
  | 'rate_limit'       // Too many requests (429)
  | 'server_error'     // Server error (5xx)
  | 'timeout';         // Request timeout

interface ChatError {
  type: ChatErrorType;
  message: string;               // User-friendly error message
  details?: string;              // Additional error details (for debugging)
  canRetry: boolean;             // Whether user can retry the action
  retryAction?: () => void;      // Function to retry (if applicable)
  redirectUrl?: string;          // URL to redirect (for auth errors)
}
```

**Usage**:
- Displayed in ErrorMessage component
- Maps to FR-020 through FR-026
- Provides clear user feedback

**Error Message Mapping** (from plan.md Section 1.6):

| Type | User Message | Can Retry | Action |
|------|--------------|-----------|--------|
| `network` | "Unable to connect. Please check your internet connection and try again." | Yes | Retry button |
| `empty_message` | "Message cannot be empty" | No | Prevent send |
| `auth_failed` | "Your session expired. Please log in again." | No | Redirect to login |
| `rate_limit` | "Too many requests. Please wait a moment and try again." | Yes | Retry after delay |
| `server_error` | "Service temporarily unavailable. Please try again later." | Yes | Retry button |
| `timeout` | "Request timed out. Please try again." | Yes | Retry button |

---

### 5. ChatRequest

Request payload sent to backend API.

**Type**: Interface
**Source**: Frontend → Backend

```typescript
interface ChatRequest {
  message: string;                // User's message content
  conversation_id?: string | null; // Optional conversation identifier
}
```

**Usage**:
- Sent from Next.js API route proxy to FastAPI backend
- Format defined in Feature 005 backend contract
- `conversation_id` included for existing conversations

**Validation Rules**:
- `message` must be non-empty string (1-5000 characters)
- `conversation_id` must be valid UUID if provided

---

### 6. ChatResponse

Response payload received from backend API.

**Type**: Interface
**Source**: Backend → Frontend (Feature 005)

```typescript
interface ChatResponse {
  response: string;               // Agent's text response
  conversation_id: string;        // Conversation identifier
  tool_calls: ToolCallInfo[];     // Tool invocations (may be empty)
}
```

**Usage**:
- Received from FastAPI backend
- Parsed and displayed in ChatContainer
- `tool_calls` rendered as ToolCallCard components

**Validation Rules**:
- `response` must be non-empty string
- `conversation_id` must be valid UUID
- `tool_calls` array may be empty (no tools invoked)

---

## Component State Models

### MessageList Component

**Props**:
```typescript
interface MessageListProps {
  messages: ChatMessage[];        // Messages to display
  isLoading?: boolean;            // Optional loading state
}
```

**State**: None (presentational component)

---

### MessageBubble Component

**Props**:
```typescript
interface MessageBubbleProps {
  message: ChatMessage;           // Message to display
}
```

**State**: None (presentational component)

**Variants**:
- User message: Right-aligned, blue background
- Assistant message: Left-aligned, gray background

---

### ChatInput Component

**Props**:
```typescript
interface ChatInputProps {
  input: string;                  // Current input value
  isLoading: boolean;             // Processing state
  isSending: boolean;             // Duplicate prevention state
  onInputChange: (value: string) => void;
  onSendMessage: () => void;      // Submit handler
}
```

**State**: None (controlled component)

**Validation**:
- Empty message prevention (FR-022)
- Disabled when `isLoading` or `isSending` (FR-008)

---

### ToolCallCard Component

**Props**:
```typescript
interface ToolCallCardProps {
  toolCall: ToolCallInfo;         // Tool call information to display
}
```

**State**: `isExpanded: boolean` (local state for collapse/expand)

**Display Format**:
```
🔧 Tool: {tool_name}
Parameters: {formatted parameters}
Result: {formatted result}
```

---

### ErrorMessage Component

**Props**:
```typescript
interface ErrorMessageProps {
  error: ChatError;               // Error to display
  onDismiss?: () => void;         // Optional dismiss handler
}
```

**State**: None (presentational component)

---

## Custom Hooks

### useChatPersistence

Custom hook for managing conversation_id in localStorage.

**Signature**:
```typescript
function useChatPersistence(): {
  conversationId: string | null;
  saveConversationId: (id: string) => void;
  clearConversationId: () => void;
}
```

**Implementation**:
```typescript
function useChatPersistence() {
  const [conversationId, setConversationId] = useState<string | null>(() => {
    if (typeof window !== 'undefined') {
      return localStorage.getItem('chat_conversation_id');
    }
    return null;
  });

  const saveConversationId = (id: string) => {
    setConversationId(id);
    localStorage.setItem('chat_conversation_id', id);
  };

  const clearConversationId = () => {
    setConversationId(null);
    localStorage.removeItem('chat_conversation_id');
  };

  return { conversationId, saveConversationId, clearConversationId };
}
```

**Usage**: FR-012 (persist conversation_id in browser storage)

---

## Data Flow Diagrams

### Message Send Flow

```
User Input
  │
  ├─► ChatInput component
  │     │
  │     ├─► Validation (FR-022)
  │     │     └─► Prevent if empty
  │     │
  │     ├─► onSendMessage callback
  │     │     │
  │     │     └─► useChat.handleSubmit
  │     │           │
  │     │           ├─► POST /api/chat/proxy
  │     │           │     │
  │     │           │     ├─► Request body: {message, conversation_id}
  │     │           │     │
  │     │           │     └─► Response: ChatResponse
  │     │           │
  │     │           └─► Update messages state
  │     │
  │     └─► Clear input field (FR-029)
  │
  └─► MessageList updates
        │
        └─► New MessageBubble + ToolCallCard(s)
```

### Conversation Persistence Flow

```
Page Load
  │
  ├─► useChatPersistence hook
  │     │
  │     ├─► Read localStorage.getItem('chat_conversation_id')
  │     │
  │     └─► Initialize conversationId state
  │
  ├─► useChat hook
  │     │
  │     ├─► Set initialMessages (FR-019)
  │     │
  │     └─► Set body.conversation_id
  │
  └─► ChatContainer displays messages

After First Message
  │
  ├─► Backend returns conversation_id
  │
  ├─► saveConversationId(id)
  │     │
  │     └─► localStorage.setItem('chat_conversation_id', id)
  │
  └─► Subsequent requests include conversation_id
```

---

## Type Guards & Utilities

### Type Guards

```typescript
function isUserMessage(message: ChatMessage): message is ChatMessage & { role: 'user' } {
  return message.role === 'user';
}

function isAssistantMessage(message: ChatMessage): message is ChatMessage & { role: 'assistant' } {
  return message.role === 'assistant';
}

function hasToolCalls(message: ChatMessage): boolean {
  return isAssistantMessage(message) && message.tool_calls !== undefined && message.tool_calls.length > 0;
}

function isRecoverableError(error: ChatError): boolean {
  return error.canRetry;
}
```

### Utility Functions

```typescript
function formatToolCallParameters(parameters: Record<string, unknown>): string {
  // Format parameters for user-friendly display
  return JSON.stringify(parameters, null, 2);
}

function formatToolCallResult(result: unknown): string {
  // Format tool result for user-friendly display
  if (typeof result === 'string') {
    return result;
  }
  return JSON.stringify(result, null, 2);
}

function getErrorMessage(error: unknown): string {
  // Extract user-friendly error message
  if (error instanceof Error) {
    return error.message;
  }
  return 'An unknown error occurred';
}
```

---

## Constants

```typescript
// Local Storage Keys
const STORAGE_KEYS = {
  CONVERSATION_ID: 'chat_conversation_id',
} as const;

// Error Messages (FR-020 to FR-026)
const ERROR_MESSAGES = {
  NETWORK: 'Unable to connect. Please check your internet connection and try again.',
  EMPTY_MESSAGE: 'Message cannot be empty',
  AUTH_FAILED: 'Your session expired. Please log in again.',
  RATE_LIMIT: 'Too many requests. Please wait a moment and try again.',
  SERVER_ERROR: 'Service temporarily unavailable. Please try again later.',
  TIMEOUT: 'Request timed out. Please try again.',
} as const;

// UI Constants
const UI_CONSTANTS = {
  MAX_MESSAGE_LENGTH: 5000,      // FR-009 (message length limit)
  SCROLL_BEHAVIOR: 'smooth',     // Auto-scroll behavior
  LOADING_DELAY: 100,            // Loading state delay (ms) - SC-007
} as const;
```

---

## References

### Backend Data Models (Feature 005)
- `Conversation` - Backend conversation entity
- `Message` - Backend message entity
- `ToolCall` - Backend tool call entity

### API Contract
- `specs/005-ai-agent-chat/contracts/chat-api.yaml` - Backend OpenAPI specification

### TypeScript Interfaces
- All interfaces defined in this document are TypeScript type definitions
- Used for type safety in React components and hooks

---

**Status**: ✅ COMPLETE - All client-side data structures defined
