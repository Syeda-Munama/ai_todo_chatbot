# API Contracts: Backend API & Data Layer for Todo Web App

## 1. Base URL and Authentication
- **Base URL**: `/api/v1` (all endpoints prefixed with this)
- **Authentication**: JWT Bearer token required for all endpoints
- **Header**: `Authorization: Bearer {jwt_token}`
- **Global Error Responses**: 401 for invalid/missing tokens

## 2. Task Endpoints

### 2.1 Create Task
- **Endpoint**: `POST /api/v1/tasks`
- **Authentication Required**: Yes

#### Request Body
```json
{
  "title": "Task title (required, 1-255 chars)",
  "description": "Task description (optional, up to 1000 chars)"
}
```

#### Success Response (201 Created)
```json
{
  "id": "uuid-of-created-task",
  "title": "Task title",
  "description": "Task description or null",
  "completed": false,
  "user_id": "uuid-of-authenticated-user",
  "created_at": "ISO 8601 timestamp",
  "updated_at": "ISO 8601 timestamp"
}
```

#### Error Responses
- **400 Bad Request**: Invalid request body (validation errors)
- **401 Unauthorized**: Invalid or missing JWT token
- **422 Unprocessable Entity**: Malformed request data

### 2.2 Get All User Tasks
- **Endpoint**: `GET /api/v1/tasks`
- **Authentication Required**: Yes
- **Query Parameters**: None currently (pagination TBD in future)

#### Success Response (200 OK)
```json
[
  {
    "id": "uuid-of-task",
    "title": "Task title",
    "description": "Task description or null",
    "completed": false,
    "user_id": "uuid-of-owner",
    "created_at": "ISO 8601 timestamp",
    "updated_at": "ISO 8601 timestamp"
  },
  ...
]
```

#### Error Responses
- **401 Unauthorized**: Invalid or missing JWT token

### 2.3 Get Specific Task
- **Endpoint**: `GET /api/v1/tasks/{task_id}`
- **Authentication Required**: Yes
- **Path Parameter**: `task_id` (UUID of the task to retrieve)

#### Success Response (200 OK)
```json
{
  "id": "uuid-of-task",
  "title": "Task title",
  "description": "Task description or null",
  "completed": false,
  "user_id": "uuid-of-owner",
  "created_at": "ISO 8601 timestamp",
  "updated_at": "ISO 8601 timestamp"
}
```

#### Error Responses
- **401 Unauthorized**: Invalid or missing JWT token
- **403 Forbidden**: User does not own this task (attempted cross-user access)
- **404 Not Found**: Task does not exist OR task exists but owned by another user
- **422 Unprocessable Entity**: Invalid task_id format

### 2.4 Update Task
- **Endpoint**: `PUT /api/v1/tasks/{task_id}`
- **Authentication Required**: Yes
- **Path Parameter**: `task_id` (UUID of the task to update)

#### Request Body
```json
{
  "title": "Updated task title (required)",
  "description": "Updated task description (can be null)",
  "completed": false
}
```

#### Success Response (200 OK)
```json
{
  "id": "uuid-of-updated-task",
  "title": "Updated task title",
  "description": "Updated task description or null",
  "completed": false,
  "user_id": "uuid-of-owner",
  "created_at": "Original creation timestamp",
  "updated_at": "ISO 8601 timestamp of update"
}
```

#### Error Responses
- **400 Bad Request**: Invalid request body (validation errors)
- **401 Unauthorized**: Invalid or missing JWT token
- **403 Forbidden**: User does not own this task
- **404 Not Found**: Task does not exist OR task exists but owned by another user
- **422 Unprocessable Entity**: Invalid task_id format

### 2.5 Partial Update Task
- **Endpoint**: `PATCH /api/v1/tasks/{task_id}`
- **Authentication Required**: Yes
- **Path Parameter**: `task_id` (UUID of the task to update)

#### Request Body
```json
{
  "title": "Optionally updated title",
  "description": "Optionally updated description",
  "completed": true
}
```

#### Success Response (200 OK)
```json
{
  "id": "uuid-of-updated-task",
  "title": "Updated or original title",
  "description": "Updated, original, or null description",
  "completed": true,
  "user_id": "uuid-of-owner",
  "created_at": "Original creation timestamp",
  "updated_at": "ISO 8601 timestamp of update"
}
```

#### Error Responses
- **400 Bad Request**: Invalid request body (validation errors)
- **401 Unauthorized**: Invalid or missing JWT token
- **403 Forbidden**: User does not own this task
- **404 Not Found**: Task does not exist OR task exists but owned by another user
- **422 Unprocessable Entity**: Invalid task_id format

### 2.6 Toggle Task Completion
- **Endpoint**: `PATCH /api/v1/tasks/{task_id}/complete`
- **Authentication Required**: Yes
- **Path Parameter**: `task_id` (UUID of the task to toggle)

#### Request Body
```json
{
  "completed": true
}
```

#### Success Response (200 OK)
```json
{
  "id": "uuid-of-toggled-task",
  "completed": true,
  "updated_at": "ISO 8601 timestamp of update"
}
```

#### Alternative Success Response (200 OK) - when setting to false
```json
{
  "id": "uuid-of-toggled-task",
  "completed": false,
  "updated_at": "ISO 8601 timestamp of update"
}
```

#### Error Responses
- **400 Bad Request**: Invalid request body (validation errors)
- **401 Unauthorized**: Invalid or missing JWT token
- **403 Forbidden**: User does not own this task
- **404 Not Found**: Task does not exist OR task exists but owned by another user
- **422 Unprocessable Entity**: Invalid task_id format

### 2.7 Delete Task
- **Endpoint**: `DELETE /api/v1/tasks/{task_id}`
- **Authentication Required**: Yes
- **Path Parameter**: `task_id` (UUID of the task to delete)

#### Success Response (204 No Content)
Empty response body (204 status code)

#### Error Responses
- **401 Unauthorized**: Invalid or missing JWT token
- **403 Forbidden**: User does not own this task
- **404 Not Found**: Task does not exist OR task exists but owned by another user
- **422 Unprocessable Entity**: Invalid task_id format

## 3. Authentication & Security

### 3.1 JWT Token Format
- **Algorithm**: HS256 (recommended) or RS256
- **Payload**: Contains user ID (`sub` field), email, and expiration
- **Expiration**: Short-lived tokens (15-30 minutes) with refresh mechanism
- **Storage**: Expected in Authorization header as Bearer token

### 3.2 User Isolation
- All task operations must validate ownership against JWT user ID
- Return 404 for tasks that exist but are owned by other users
- Never return another user's task data
- Apply user_id filters at the database level for security

### 3.3 Error Response Format
```json
{
  "detail": "Human-readable error message"
}
```

## 4. Common HTTP Status Codes

- **200 OK**: Request successful with response body
- **201 Created**: New resource created successfully
- **204 No Content**: Request successful, no response body
- **400 Bad Request**: Invalid request parameters or body
- **401 Unauthorized**: Invalid or missing authentication
- **403 Forbidden**: Valid auth but insufficient permissions
- **404 Not Found**: Resource not found OR access denied to prevent enumeration
- **422 Unprocessable Entity**: Request well-formed but contains semantic errors
- **500 Internal Server Error**: Unexpected server error

## 5. Validation Rules

### 5.1 Task Title
- Length: 1-255 characters
- Required for creation and updates
- Cannot be empty or whitespace-only

### 5.2 Task Description
- Length: 0-1000 characters
- Optional field
- Can be null

### 5.3 Task Completion
- Boolean value only (true/false)
- Defaults to false on creation
- Can be toggled with PATCH /complete endpoint