# Research: Backend API & Data Layer for Todo Web App

## 1. SQLModel & Neon PostgreSQL Integration

### 1.1 Overview
SQLModel is a library that combines SQLAlchemy and Pydantic, providing both ORM capabilities and data validation. It's well-suited for the FastAPI ecosystem with strong Pydantic integration.

### 1.2 Best Practices for SQLModel with Neon PostgreSQL
- Use async engines for better performance in web applications
- Configure connection pooling with appropriate settings for Neon
- Implement proper transaction management patterns
- Use Alembic for database migrations if needed

### 1.3 Foreign Key Relationships
- Define User and Task models with proper foreign key relationship
- Use UUID as primary keys for better security (harder to enumerate)
- Index foreign key fields for performance (especially user_id)
- Implement cascade delete if needed, or soft-delete for audit trails

### 1.4 Connection Management
- Use dependency injection for database sessions in FastAPI
- Implement proper context managers for session cleanup
- Handle connection timeouts and retries appropriately
- Consider using Neon's connection pooling features

## 2. FastAPI Security & JWT Integration

### 2.1 FastAPI Dependency Injection for JWT
- Create a dependency function that extracts and validates JWT
- Use HTTPBearer for token authentication scheme
- Integrate with Pydantic models for automatic validation
- Handle exceptions gracefully with proper error responses

### 2.2 Security Schemes and Middleware
- FastAPI provides built-in OAuth2 with Bearer token support
- Custom dependencies can validate JWT claims and extract user data
- Global middleware can be used for authentication, but dependency injection is more flexible
- Use FastAPI's automatic OpenAPI documentation for security schemes

### 2.3 Error Handling for Authentication
- Use HTTP 401 for authentication failures (unauthorized)
- Use HTTP 403 for authorization failures (forbidden)
- Use HTTP 404 to prevent user enumeration when accessing others' resources
- Provide clear but non-exploitative error messages

## 3. Task Ownership Enforcement

### 3.1 User Isolation Patterns
- Never trust user ID from request parameters for authorization
- Always compare authenticated user ID (from JWT) with resource owner
- Use database-level filtering (WHERE user_id = authenticated_user_id)
- Validate ownership in both queries and mutations

### 3.2 HTTP Status Code Strategy
- 200: Successful read operations for owned resources
- 201: Successful create operations
- 401: Missing or invalid JWT token
- 403: Attempting to access resource owned by another user
- 404: Resource does not exist OR resource exists but owned by another user
- 422: Invalid request data

### 3.3 Prevention of User Enumeration
- Return 404 for both non-existent resources and resources owned by others
- Don't reveal if a resource exists but belongs to another user
- Use consistent error message phrasing
- Consider rate limiting for additional protection

## 4. API Design Best Practices

### 4.1 RESTful Endpoint Design
- Use nouns for resources (tasks, users) rather than verbs
- Use plural forms for collections (/tasks, not /task)
- Use path parameters for specific resource IDs
- Use query parameters for filtering, sorting, pagination
- Design for consistency across similar resources

### 4.2 Request/Response Schemas
- Define Pydantic models for all request and response bodies
- Use different models for creation vs update vs response
- Include proper validation constraints
- Consider using separate models for security-sensitive responses

### 4.3 Database Indexing Strategy
- Index foreign key fields (user_id) for fast lookups
- Consider composite indexes for complex queries
- Index frequently queried fields
- Be mindful of performance trade-offs with write-heavy operations

## 5. Testing Strategy

### 5.1 Unit Testing
- Test individual functions and methods in isolation
- Mock database and authentication dependencies
- Verify business logic correctness
- Test edge cases and error conditions

### 5.2 Integration Testing
- Test complete API endpoints with real database
- Verify authentication and authorization work correctly
- Test cross-user access prevention
- Validate proper error responses

### 5.3 Security Testing
- Verify that authentication is required for all endpoints
- Test that users cannot access others' data
- Validate proper error responses don't leak information
- Test for common security vulnerabilities

## 6. Implementation Approach

Based on the research, the recommended approach is to:

1. Implement User and Task models with SQLModel and proper relationships
2. Create JWT validation dependency that extracts user ID from tokens
3. Design API endpoints that filter by authenticated user ID
4. Implement proper error handling with appropriate HTTP status codes
5. Create comprehensive tests that verify security requirements
6. Use database-level filtering rather than application-level filtering for security

This approach ensures security by design, with database-level enforcement of user isolation while maintaining good performance through proper indexing.