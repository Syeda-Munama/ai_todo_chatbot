# Data Model: Authentication & User Identity Management for Todo Web App

## 1. User Entity

### 1.1 User Model (SQLModel)
```python
class User(SQLModel, table=True):
    id: UUID = Field(default_factory=uuid4, primary_key=True)
    email: str = Field(sa_column=Column(String, unique=True, index=True, nullable=False))
    first_name: Optional[str] = Field(default=None)
    last_name: Optional[str] = Field(default=None)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    is_active: bool = Field(default=True)
    email_verified: bool = Field(default=False)

    # Relationships (if needed)
    # todos: List[Todo] = Relationship(back_populates="user")
```

### 1.2 User Identity Claims in JWT
The JWT token will contain the following claims:

**Standard Claims:**
- `sub`: Subject (user ID) - unique identifier for the user
- `exp`: Expiration time - when the token expires (e.g., 1 hour from creation)
- `iat`: Issued at time - when the token was issued
- `iss`: Issuer - identifies the principal that issued the JWT

**Custom Claims:**
- `user_id`: The user's unique identifier (UUID)
- `email`: The user's email address
- `name`: User's full name (optional, if available)

### 1.3 Token Structure Example
```json
{
  "sub": "12345678-1234-1234-1234-123456789abc",
  "exp": 1678886400,
  "iat": 1678882800,
  "iss": "todo-web-app",
  "user_id": "12345678-1234-1234-1234-123456789abc",
  "email": "user@example.com",
  "name": "John Doe"
}
```

## 2. Authentication Session Representation

### 2.1 Session Data Structure (Client-side)
While maintaining statelessness on the backend, the frontend will maintain session state:

```typescript
interface AuthSession {
  user: {
    id: string;
    email: string;
    name?: string;
  };
  accessToken: string; // JWT token
  refreshToken?: string; // If refresh tokens are implemented
  expiresAt: Date;
}
```

### 2.2 Authentication Response Format
Upon successful authentication (signup/login):

```json
{
  "user": {
    "id": "12345678-1234-1234-1234-123456789abc",
    "email": "user@example.com",
    "name": "John Doe"
  },
  "accessToken": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "expiresIn": 3600
}
```

## 3. Database Schema Considerations

### 3.1 User Table Schema
The user table will be managed by Better Auth initially, but we'll define our own User model for backend operations:

- `id`: Primary key, UUID, indexed
- `email`: String, unique constraint, indexed, not null
- `first_name`: String, optional
- `last_name`: String, optional
- `created_at`: DateTime, not null, defaults to now()
- `updated_at`: DateTime, not null, defaults to now()
- `is_active`: Boolean, defaults to true
- `email_verified`: Boolean, defaults to false

### 3.2 Indexing Strategy
- Primary key on `id`
- Unique constraint and index on `email`
- Index on `email_verified` if frequently queried
- Composite indexes if multiple columns are commonly queried together

## 4. JWT Token Configuration

### 4.1 Token Expiration Policy
- Access Token: 1 hour (3600 seconds) by default
- Refresh Token: 7 days (604800 seconds) if refresh tokens are implemented
- Shorter durations for more sensitive operations

### 4.2 Signature Algorithm
- Algorithm: HS256 (HMAC with SHA-256)
- Secret: Stored in environment variable (JWT_SECRET)
- Key rotation strategy: TBD, possibly using JWK sets for advanced implementations

## 5. Relationships

### 5.1 User and Application Data
The authenticated user will be associated with application data (e.g., todos) through the user_id field:

```sql
CREATE TABLE todos (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    title VARCHAR(255) NOT NULL,
    description TEXT,
    user_id UUID NOT NULL REFERENCES users(id),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    is_completed BOOLEAN DEFAULT FALSE
);
```

The user_id in JWT tokens will be used to enforce access controls on user-specific data without requiring session lookups.