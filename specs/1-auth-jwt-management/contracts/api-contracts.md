# Authentication API Contracts

## 1. User Registration Endpoint

### Request
- **URL**: `/api/auth/signup`
- **Method**: POST
- **Headers**:
  - `Content-Type: application/json`
- **Body**:
```json
{
  "email": "user@example.com",
  "password": "securePassword123",
  "firstName": "John",
  "lastName": "Doe"
}
```

### Success Response (201 Created)
```json
{
  "user": {
    "id": "123e4567-e89b-12d3-a456-426614174000",
    "email": "user@example.com",
    "firstName": "John",
    "lastName": "Doe"
  },
  "accessToken": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "expiresIn": 3600
}
```

### Error Responses
- **400 Bad Request**: Invalid input (malformed email, weak password)
- **409 Conflict**: Email already exists

## 2. User Login Endpoint

### Request
- **URL**: `/api/auth/signin`
- **Method**: POST
- **Headers**:
  - `Content-Type: application/json`
- **Body**:
```json
{
  "email": "user@example.com",
  "password": "securePassword123"
}
```

### Success Response (200 OK)
```json
{
  "user": {
    "id": "123e4567-e89b-12d3-a456-426614174000",
    "email": "user@example.com",
    "firstName": "John",
    "lastName": "Doe"
  },
  "accessToken": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "expiresIn": 3600
}
```

### Error Responses
- **400 Bad Request**: Missing email or password
- **401 Unauthorized**: Invalid credentials

## 3. Protected API Endpoint Example

### Request
- **URL**: `/api/todos`
- **Method**: GET
- **Headers**:
  - `Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...`

### Success Response (200 OK)
```json
[
  {
    "id": "456e7890-f12g-34h5-i67j-527725285111",
    "title": "Sample Todo",
    "completed": false,
    "userId": "123e4567-e89b-12d3-a456-426614174000"
  }
]
```

### Error Responses
- **401 Unauthorized**: Missing or invalid token

## 4. JWT Token Claims Structure

The JWT access token will contain the following claims:

```json
{
  "sub": "123e4567-e89b-12d3-a456-426614174000", // User ID
  "email": "user@example.com",
  "name": "John Doe",
  "iat": 1678882800, // Issued At
  "exp": 1678886400  // Expiration Time
}
```