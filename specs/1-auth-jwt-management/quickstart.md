# Quickstart Guide: Authentication & User Identity Management

## Prerequisites

Before implementing the authentication system, ensure you have:

- Node.js 18+ installed for the frontend
- Python 3.11+ installed for the backend
- A Neon PostgreSQL database set up
- Understanding of JWT and stateless authentication concepts

## 1. Environment Setup

### 1.1 Backend Environment Variables

Create a `.env` file in the backend directory:

```bash
JWT_SECRET=your-super-secret-jwt-key-here-make-it-long-and-random
DATABASE_URL=your-neon-postgres-connection-string
```

> ⚠️ **Security Warning**: In production, use a strong, randomly generated JWT_SECRET that is at least 32 characters long. Store it in a secure secret management system.

### 1.2 Frontend Environment Variables

Create a `.env.local` file in the frontend directory:

```bash
NEXT_PUBLIC_BETTER_AUTH_URL=http://localhost:8000
NEXT_PUBLIC_JWT_ENABLED=true
```

## 2. Backend Implementation Steps

### 2.1 Install Dependencies

```bash
pip install fastapi uvicorn sqlmodel psycopg2-binary python-jose[cryptography] python-multipart python-dotenv
```

### 2.2 Create JWT Utilities

Create `backend/src/auth/jwt_handler.py`:

```python
from datetime import datetime, timedelta
from typing import Optional
import os
from jose import JWTError, jwt

SECRET_KEY = os.getenv("JWT_SECRET")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def verify_token(token: str):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            return None
        return payload
    except JWTError:
        return None
```

### 2.3 Create Authentication Middleware

Create `backend/src/auth/middleware.py`:

```python
from fastapi import HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from .jwt_handler import verify_token

security = HTTPBearer()

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    user_data = verify_token(token)
    if user_data is None:
        raise HTTPException(
            status_code=401,
            detail="Could not validate credentials"
        )
    return user_data
```

## 3. Frontend Implementation Steps

### 3.1 Install Dependencies

```bash
npm install better-auth @better-auth/react
```

### 3.2 Configure Better Auth Client

Create `frontend/src/lib/auth.js`:

```javascript
import { createAuthClient } from "better-auth/client";
import { reactHooks } from "@better-auth/react";

export const authClient = createAuthClient({
  baseURL: process.env.NEXT_PUBLIC_BETTER_AUTH_URL,
  plugins: [
    // JWT plugin configuration
  ]
});

export const { useSession } = reactHooks(authClient);
```

### 3.3 Create API Client with JWT

Create `frontend/src/components/api/client.js`:

```javascript
import axios from 'axios';

const apiClient = axios.create({
  baseURL: '/api',
});

// Request interceptor to add JWT token
apiClient.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor to handle 401 errors
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Redirect to login or clear auth state
      localStorage.removeItem('access_token');
      window.location.href = '/sign-in';
    }
    return Promise.reject(error);
  }
);

export default apiClient;
```

## 4. Testing the Authentication Flow

### 4.1 Test User Registration

1. Navigate to `/sign-up` page
2. Register with a valid email and password
3. Verify that you receive an access token

### 4.2 Test User Login

1. Navigate to `/sign-in` page
2. Log in with your credentials
3. Verify that you receive an access token and can access protected resources

### 4.3 Test Protected API Access

1. Make an API request to a protected endpoint
2. Verify that the request succeeds with proper JWT in header
3. Test that requests without JWT return 401 Unauthorized

## 5. Troubleshooting

### 5.1 Common Issues

**JWT Secret Issues:**
- Ensure the same JWT_SECRET is used in both frontend and backend
- Verify the secret is at least 32 characters long

**Token Validation Failures:**
- Check that token format is "Bearer <token>"
- Verify token hasn't expired
- Ensure JWT_SECRET matches between frontend and backend

**Environment Variable Problems:**
- Verify .env files are properly loaded
- Check that NEXT_PUBLIC variables are prefixed correctly in frontend

## 6. Security Best Practices

- Never expose JWT_SECRET in client-side code
- Use HTTPS in production to prevent token interception
- Implement proper token refresh mechanisms
- Validate tokens on every request to protected resources
- Consider implementing token blacklisting for logout functionality