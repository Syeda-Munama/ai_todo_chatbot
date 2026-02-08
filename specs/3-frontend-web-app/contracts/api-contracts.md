# API Contracts: Frontend Web Application for Todo Web App

## 1. Base URL and Configuration
- **Base URL**: API endpoints defined by backend service
- **Authentication**: JWT Bearer token required for all endpoints except auth
- **Header**: `Authorization: Bearer {jwt_token}` for authenticated requests
- **Content-Type**: `application/json` for request bodies
- **Response Format**: JSON responses with consistent structure

## 2. Authentication Endpoints

### 2.1 Sign Up
- **Endpoint**: `POST /api/v1/auth/register`
- **Authentication Required**: No

#### Request Body
```json
{
  "email": "user@example.com",
  "password": "securePassword123",
  "firstName": "John",
  "lastName": "Doe"
}
```

#### Success Response (201 Created)
```json
{
  "user": {
    "id": "uuid-of-created-user",
    "email": "user@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "is_active": true,
    "email_verified": false,
    "created_at": "ISO 8601 timestamp",
    "updated_at": "ISO 8601 timestamp"
  },
  "access_token": "jwt-token-string",
  "token_type": "bearer",
  "expires_in": 900
}
```

#### Error Responses
- **400 Bad Request**: Invalid request body (validation errors)
- **409 Conflict**: User with this email already exists
- **422 Unprocessable Entity**: Malformed request data

### 2.2 Sign In
- **Endpoint**: `POST /api/v1/auth/login`
- **Authentication Required**: No

#### Request Body
```json
{
  "email": "user@example.com",
  "password": "securePassword123"
}
```

#### Success Response (200 OK)
```json
{
  "user": {
    "id": "uuid-of-user",
    "email": "user@example.com",
    "first_name": "John",
    "last_name": "Doe",
    "is_active": true,
    "email_verified": false,
    "created_at": "ISO 8601 timestamp",
    "updated_at": "ISO 8601 timestamp"
  },
  "access_token": "jwt-token-string",
  "token_type": "bearer",
  "expires_in": 900
}
```

#### Error Responses
- **400 Bad Request**: Missing email or password
- **401 Unauthorized**: Invalid credentials
- **422 Unprocessable Entity**: Malformed request data

### 2.3 Logout
- **Endpoint**: `POST /api/v1/auth/logout`
- **Authentication Required**: Yes

#### Success Response (200 OK)
```json
{
  "message": "Successfully logged out and token invalidated"
}
```

#### Error Responses
- **401 Unauthorized**: Invalid or missing JWT token
- **403 Forbidden**: Token has been invalidated

## 3. Task Endpoints

### 3.1 Get All User Tasks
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

### 3.2 Create Task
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

### 3.3 Get Specific Task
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

### 3.4 Update Task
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

### 3.5 Partial Update Task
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

### 3.6 Toggle Task Completion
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

### 3.7 Delete Task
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

## 4. Frontend Error Handling

### 4.1 Common Error Response Format
```json
{
  "detail": "Human-readable error message"
}
```

### 4.2 Frontend Error Types
- **Network Error**: Unable to reach the server
- **Authentication Error**: JWT token invalid or expired (401)
- **Authorization Error**: User lacks permission for action (403)
- **Validation Error**: Invalid request data (400, 422)
- **Resource Not Found**: Requested resource doesn't exist (404)

## 5. Frontend API Client Specifications

### 5.1 Authentication Handling
- Automatically include Authorization header for authenticated requests
- Intercept 401 responses and redirect to login
- Handle token refresh if needed
- Store and retrieve JWT token from secure storage

### 5.2 Request Interception
- Add common headers (Content-Type, Authorization)
- Log requests in development mode
- Handle timeout scenarios
- Retry failed requests with exponential backoff

### 5.3 Response Processing
- Parse JSON responses
- Handle different HTTP status codes appropriately
- Transform API responses to internal data structures
- Cache responses when appropriate

## 6. Common HTTP Status Codes

- **200 OK**: Request successful with response body
- **201 Created**: New resource created successfully
- **204 No Content**: Request successful, no response body
- **400 Bad Request**: Invalid request parameters or body
- **401 Unauthorized**: Invalid or missing authentication
- **403 Forbidden**: Valid auth but insufficient permissions
- **404 Not Found**: Resource not found OR access denied to prevent enumeration
- **422 Unprocessable Entity**: Request well-formed but contains semantic errors
- **500 Internal Server Error**: Unexpected server error

## 7. Validation Rules

### 7.1 Task Title
- Length: 1-255 characters
- Required for creation and updates
- Cannot be empty or whitespace-only

### 7.2 Task Description
- Length: 0-1000 characters
- Optional field
- Can be null

### 7.3 Task Completion
- Boolean value only (true/false)
- Defaults to false on creation
- Can be toggled with PATCH /complete endpoint

## 8. Security Considerations

### 8.1 JWT Token Handling
- Securely stored in browser (preferably httpOnly cookie)
- Included in Authorization header for all authenticated requests
- Checked for expiration before each request
- Removed from storage on logout

### 8.2 Cross-Origin Resource Sharing (CORS)
- Proper CORS configuration in API requests
- Credential handling with proper domain restrictions
- Prevention of CSRF attacks with appropriate tokens

### 8.3 Data Sanitization
- Input validation on the frontend
- Sanitization of user-generated content before submission
- Prevention of XSS attacks through proper output encoding