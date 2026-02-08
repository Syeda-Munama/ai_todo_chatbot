# MCP Tools Schema

**Feature**: 004-mcp-task-tools
**Date**: 2026-02-08
**Protocol**: Model Context Protocol (MCP)
**Transport**: Stdio (JSON-RPC 2.0)

## Overview

This document defines the MCP tool contracts for task management operations. Each tool is exposed via the MCP protocol for AI agent invocation.

## Tool Naming Convention

All tools use `snake_case` naming:
- `add_task`
- `list_tasks`
- `complete_task`
- `update_task`
- `delete_task`

## Common Parameters

### `user_id` (required for all tools)

**Type**: `string` (UUID)
**Format**: `xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx`
**Description**: Unique identifier of the authenticated user on whose behalf the tool is being invoked
**Validation**:
- Must be a valid UUID string
- Must reference an existing User in the database
- Used for ownership validation and data isolation

**Example**: `"a1b2c3d4-e5f6-7890-abcd-ef1234567890"`

---

## Tool 1: add_task

**Purpose**: Create a new task for a user

**MCP Tool Definition**:
```json
{
  "name": "add_task",
  "description": "Create a new task for the authenticated user. Tasks represent todo items that can be tracked and completed.",
  "inputSchema": {
    "type": "object",
    "properties": {
      "user_id": {
        "type": "string",
        "description": "Unique identifier of the authenticated user (UUID)",
        "format": "uuid"
      },
      "title": {
        "type": "string",
        "description": "Task title (1-255 characters)",
        "minLength": 1,
        "maxLength": 255
      },
      "description": {
        "type": "string",
        "description": "Optional detailed task description (max 1000 characters)",
        "maxLength": 1000
      }
    },
    "required": ["user_id", "title"]
  }
}
```

**Request Example**:
```json
{
  "user_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "title": "Buy groceries",
  "description": "Milk, eggs, bread, and vegetables"
}
```

**Success Response** (200):
```json
{
  "success": true,
  "data": {
    "task_id": "f47ac10b-58cc-4372-a567-0e02b2c3d479",
    "title": "Buy groceries",
    "description": "Milk, eggs, bread, and vegetables",
    "completed": false,
    "created_at": "2026-02-08T12:34:56Z",
    "updated_at": "2026-02-08T12:34:56Z"
  }
}
```

**Error Responses**:

**Validation Error** (400):
```json
{
  "success": false,
  "error": {
    "code": "VALIDATION_FAILED",
    "message": "Title is required and must be between 1 and 255 characters",
    "details": {
      "field": "title",
      "constraint": "minLength"
    }
  }
}
```

**User Not Found** (404):
```json
{
  "success": false,
  "error": {
    "code": "USER_NOT_FOUND",
    "message": "User not found or access denied",
    "details": {}
  }
}
```

**Database Error** (500):
```json
{
  "success": false,
  "error": {
    "code": "DATABASE_ERROR",
    "message": "Failed to create task. Please try again.",
    "details": {}
  }
}
```

**Functional Requirements Coverage**:
- FR-006: Create tasks via add_task tool
- FR-007: Validate title requirements
- FR-008: Associate tasks with user_id
- FR-009: Return task_id on success
- FR-010: Validation error responses

---

## Tool 2: list_tasks

**Purpose**: Retrieve all tasks for a specific user

**MCP Tool Definition**:
```json
{
  "name": "list_tasks",
  "description": "Retrieve all tasks for the authenticated user. Returns only tasks owned by the user (user isolation enforced).",
  "inputSchema": {
    "type": "object",
    "properties": {
      "user_id": {
        "type": "string",
        "description": "Unique identifier of the authenticated user (UUID)",
        "format": "uuid"
      },
      "status_filter": {
        "type": "string",
        "description": "Optional filter by completion status",
        "enum": ["all", "active", "completed"],
        "default": "all"
      }
    },
    "required": ["user_id"]
  }
}
```

**Request Example**:
```json
{
  "user_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "status_filter": "active"
}
```

**Success Response** (200):
```json
{
  "success": true,
  "data": {
    "tasks": [
      {
        "task_id": "f47ac10b-58cc-4372-a567-0e02b2c3d479",
        "title": "Buy groceries",
        "description": "Milk, eggs, bread, and vegetables",
        "completed": false,
        "created_at": "2026-02-08T12:34:56Z",
        "updated_at": "2026-02-08T12:34:56Z"
      },
      {
        "task_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567891",
        "title": "Write report",
        "description": "Complete Q1 sales report",
        "completed": false,
        "created_at": "2026-02-08T13:45:00Z",
        "updated_at": "2026-02-08T13:45:00Z"
      }
    ],
    "count": 2
  }
}
```

**Empty List Response** (200):
```json
{
  "success": true,
  "data": {
    "tasks": [],
    "count": 0
  }
}
```

**Error Responses**:

**User Not Found** (404):
```json
{
  "success": false,
  "error": {
    "code": "USER_NOT_FOUND",
    "message": "User not found or access denied",
    "details": {}
  }
}
```

**Database Error** (500):
```json
{
  "success": false,
  "error": {
    "code": "DATABASE_ERROR",
    "message": "Failed to retrieve tasks. Please try again.",
    "details": {}
  }
}
```

**Functional Requirements Coverage**:
- FR-011: Retrieve tasks via list_tasks tool
- FR-012: User isolation enforced
- FR-013: Return complete task details
- FR-014: Return empty list (not error) when no tasks
- FR-015: Prevent cross-user data leakage

---

## Tool 3: complete_task

**Purpose**: Mark a task as completed

**MCP Tool Definition**:
```json
{
  "name": "complete_task",
  "description": "Mark a task as completed. Only the task owner can complete their own tasks.",
  "inputSchema": {
    "type": "object",
    "properties": {
      "user_id": {
        "type": "string",
        "description": "Unique identifier of the authenticated user (UUID)",
        "format": "uuid"
      },
      "task_id": {
        "type": "string",
        "description": "Unique identifier of the task to complete (UUID)",
        "format": "uuid"
      }
    },
    "required": ["user_id", "task_id"]
  }
}
```

**Request Example**:
```json
{
  "user_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "task_id": "f47ac10b-58cc-4372-a567-0e02b2c3d479"
}
```

**Success Response** (200):
```json
{
  "success": true,
  "data": {
    "task_id": "f47ac10b-58cc-4372-a567-0e02b2c3d479",
    "title": "Buy groceries",
    "description": "Milk, eggs, bread, and vegetables",
    "completed": true,
    "updated_at": "2026-02-08T14:30:00Z"
  }
}
```

**Error Responses**:

**Task Not Found** (404):
```json
{
  "success": false,
  "error": {
    "code": "TASK_NOT_FOUND",
    "message": "Task not found or access denied",
    "details": {}
  }
}
```

**Access Denied** (403):
```json
{
  "success": false,
  "error": {
    "code": "ACCESS_DENIED",
    "message": "You do not have permission to complete this task",
    "details": {}
  }
}
```

**Database Error** (500):
```json
{
  "success": false,
  "error": {
    "code": "DATABASE_ERROR",
    "message": "Failed to update task. Please try again.",
    "details": {}
  }
}
```

**Idempotent Behavior**:
- Invoking complete_task on an already-completed task returns success (no error)
- `updated_at` timestamp is updated on each invocation

**Functional Requirements Coverage**:
- FR-016: Mark tasks as completed
- FR-017: Validate task ownership
- FR-018: Persist completion status
- FR-019: Return success response
- FR-020: Authorization error for cross-user access

---

## Tool 4: update_task

**Purpose**: Update task title and/or description

**MCP Tool Definition**:
```json
{
  "name": "update_task",
  "description": "Update task title and/or description. Only the task owner can update their own tasks. At least one field (title or description) must be provided.",
  "inputSchema": {
    "type": "object",
    "properties": {
      "user_id": {
        "type": "string",
        "description": "Unique identifier of the authenticated user (UUID)",
        "format": "uuid"
      },
      "task_id": {
        "type": "string",
        "description": "Unique identifier of the task to update (UUID)",
        "format": "uuid"
      },
      "title": {
        "type": "string",
        "description": "New task title (1-255 characters)",
        "minLength": 1,
        "maxLength": 255
      },
      "description": {
        "type": "string",
        "description": "New task description (max 1000 characters, or null to clear)",
        "maxLength": 1000
      }
    },
    "required": ["user_id", "task_id"],
    "anyOf": [
      {"required": ["title"]},
      {"required": ["description"]}
    ]
  }
}
```

**Request Example**:
```json
{
  "user_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "task_id": "f47ac10b-58cc-4372-a567-0e02b2c3d479",
  "title": "Buy groceries and cook dinner",
  "description": "Milk, eggs, bread, vegetables, and ingredients for pasta"
}
```

**Success Response** (200):
```json
{
  "success": true,
  "data": {
    "task_id": "f47ac10b-58cc-4372-a567-0e02b2c3d479",
    "title": "Buy groceries and cook dinner",
    "description": "Milk, eggs, bread, vegetables, and ingredients for pasta",
    "completed": false,
    "updated_at": "2026-02-08T15:00:00Z"
  }
}
```

**Error Responses**:

**Validation Error** (400):
```json
{
  "success": false,
  "error": {
    "code": "VALIDATION_FAILED",
    "message": "At least one field (title or description) must be provided",
    "details": {}
  }
}
```

**Task Not Found** (404):
```json
{
  "success": false,
  "error": {
    "code": "TASK_NOT_FOUND",
    "message": "Task not found or access denied",
    "details": {}
  }
}
```

**Access Denied** (403):
```json
{
  "success": false,
  "error": {
    "code": "ACCESS_DENIED",
    "message": "You do not have permission to update this task",
    "details": {}
  }
}
```

**Database Error** (500):
```json
{
  "success": false,
  "error": {
    "code": "DATABASE_ERROR",
    "message": "Failed to update task. Please try again.",
    "details": {}
  }
}
```

**Partial Updates**:
- Only provided fields are updated
- If `description` is set to `null`, it clears the description
- `updated_at` timestamp is always updated

**Functional Requirements Coverage**:
- FR-021: Update task fields
- FR-022: Validate task ownership
- FR-023: Validate updated fields
- FR-024: Persist updates
- FR-025: Return success response
- FR-026: Authorization error for cross-user access

---

## Tool 5: delete_task

**Purpose**: Permanently delete a task

**MCP Tool Definition**:
```json
{
  "name": "delete_task",
  "description": "Permanently delete a task. This operation cannot be undone. Only the task owner can delete their own tasks.",
  "inputSchema": {
    "type": "object",
    "properties": {
      "user_id": {
        "type": "string",
        "description": "Unique identifier of the authenticated user (UUID)",
        "format": "uuid"
      },
      "task_id": {
        "type": "string",
        "description": "Unique identifier of the task to delete (UUID)",
        "format": "uuid"
      }
    },
    "required": ["user_id", "task_id"]
  }
}
```

**Request Example**:
```json
{
  "user_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "task_id": "f47ac10b-58cc-4372-a567-0e02b2c3d479"
}
```

**Success Response** (200):
```json
{
  "success": true,
  "data": {
    "message": "Task deleted successfully",
    "task_id": "f47ac10b-58cc-4372-a567-0e02b2c3d479"
  }
}
```

**Error Responses**:

**Task Not Found** (404):
```json
{
  "success": false,
  "error": {
    "code": "TASK_NOT_FOUND",
    "message": "Task not found or access denied",
    "details": {}
  }
}
```

**Access Denied** (403):
```json
{
  "success": false,
  "error": {
    "code": "ACCESS_DENIED",
    "message": "You do not have permission to delete this task",
    "details": {}
  }
}
```

**Database Error** (500):
```json
{
  "success": false,
  "error": {
    "code": "DATABASE_ERROR",
    "message": "Failed to delete task. Please try again.",
    "details": {}
  }
}
```

**Idempotent Behavior**:
- Deleting an already-deleted task returns "Task not found" (404)
- Operation is not idempotent in the success case (can't delete twice)

**Functional Requirements Coverage**:
- FR-027: Permanent task removal
- FR-028: Validate task ownership
- FR-029: Remove task from database
- FR-030: Return success response
- FR-031: Authorization error for cross-user access

---

## Error Code Reference

| Error Code | HTTP Status | Description |
|------------|-------------|-------------|
| `VALIDATION_FAILED` | 400 | Request validation failed (missing/invalid parameters) |
| `USER_NOT_FOUND` | 404 | User does not exist in the system |
| `TASK_NOT_FOUND` | 404 | Task does not exist or user doesn't own it |
| `ACCESS_DENIED` | 403 | User doesn't have permission for this operation |
| `DATABASE_ERROR` | 500 | Database operation failed |
| `INTERNAL_ERROR` | 500 | Unexpected server error |

---

## Response Format Standards

### Success Response Format

All tools return success responses in this format:
```json
{
  "success": true,
  "data": {
    // Tool-specific data
  }
}
```

### Error Response Format

All tools return error responses in this format:
```json
{
  "success": false,
  "error": {
    "code": "ERROR_CODE",
    "message": "Human-readable error message",
    "details": {
      // Additional error context (optional)
    }
  }
}
```

---

## MCP Protocol Integration

### Tool Discovery

MCP clients can discover available tools via the `tools/list` endpoint:

**Request**:
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "tools/list"
}
```

**Response**:
```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "tools": [
      {
        "name": "add_task",
        "description": "Create a new task for the authenticated user...",
        "inputSchema": { /* JSON Schema */ }
      },
      // ... other tools
    ]
  }
}
```

### Tool Invocation

MCP clients invoke tools via the `tools/call` endpoint:

**Request**:
```json
{
  "jsonrpc": "2.0",
  "id": 2,
  "method": "tools/call",
  "params": {
    "name": "add_task",
    "arguments": {
      "user_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
      "title": "Buy groceries",
      "description": "Milk, eggs, bread"
    }
  }
}
```

**Response**:
```json
{
  "jsonrpc": "2.0",
  "id": 2,
  "result": {
    "success": true,
    "data": {
      "task_id": "f47ac10b-58cc-4372-a567-0e02b2c3d479",
      "title": "Buy groceries",
      "description": "Milk, eggs, bread",
      "completed": false,
      "created_at": "2026-02-08T12:34:56Z",
      "updated_at": "2026-02-08T12:34:56Z"
    }
  }
}
```

---

## Security Considerations

### User Isolation Enforcement

**All tools MUST**:
1. Validate `user_id` references an existing User
2. Filter all Task queries by `user_id`
3. Return 404 (not 403) for ownership validation failures (security best practice)

### Input Validation

**All tools MUST**:
1. Validate parameter types (UUID format for IDs)
2. Validate string lengths (title: 1-255, description: max 1000)
3. Sanitize inputs to prevent injection attacks
4. Return validation errors with specific field information

### Audit Logging

**All tool invocations MUST**:
1. Log to ToolInvocationLog table
2. Include: timestamp, user_id, tool_name, parameters, result/error, execution_duration_ms
3. Enable traceability per Constitution Principle VII

---

## Testing Contracts

### Unit Test Coverage

Each tool should have unit tests covering:
- ✅ Happy path (valid inputs, successful operation)
- ✅ Validation errors (missing required fields, invalid formats)
- ✅ User not found (invalid user_id)
- ✅ Task not found (invalid task_id)
- ✅ Access denied (cross-user access attempts)
- ✅ Database errors (connection failures, constraint violations)

### Integration Test Coverage

MCP server integration tests should cover:
- ✅ Tool discovery via `tools/list`
- ✅ Tool invocation via `tools/call`
- ✅ Response format validation
- ✅ Error handling and response codes
- ✅ User isolation enforcement (no cross-user data leakage)

---

## Summary

**Total Tools**: 5
- `add_task`: Create new tasks
- `list_tasks`: Retrieve user's tasks (with optional status filter)
- `complete_task`: Mark tasks as completed
- `update_task`: Update task title/description
- `delete_task`: Permanently delete tasks

**Common Patterns**:
- All tools require `user_id` parameter (UUID string)
- All tools enforce user isolation at database level
- All tools return structured responses (success or error)
- All tools log invocations for audit trail
- Ownership validation returns 404 (not 403) for security

**Compliance**:
- ✅ Constitution Principle II: Strong User Isolation & Security
- ✅ Constitution Principle III: Tool-First AI Interaction
- ✅ Constitution Principle IV: Stateless Server Design
- ✅ Constitution Principle VII: Agent Decision Traceability
