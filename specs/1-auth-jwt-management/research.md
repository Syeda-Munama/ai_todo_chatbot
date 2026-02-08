# Research: Authentication & User Identity Management for Todo Web App

## 1. Better Auth Research

### 1.1 Overview
Better Auth is a flexible authentication solution that supports various authentication methods including email/password, OAuth providers, and JWT tokens. It's designed to work seamlessly with Next.js applications.

### 1.2 Installation and Setup
- Package: `better-auth`
- Additional packages needed: `better-auth/client`, JWT plugin
- Requires server-side configuration for backend operations
- Client-side integration for frontend operations

### 1.3 JWT Plugin Features
- Generates JWT tokens upon successful authentication
- Configurable token expiration times
- Customizable token payloads with user identity claims
- Supports both HS256 and RS256 signing algorithms

## 2. Next.js Integration Patterns

### 2.1 App Router Compatibility
- Better Auth supports Next.js App Router (app/) structure
- Server Actions can be used for authentication operations
- Client Components can access auth state using Better Auth hooks
- Middleware can protect routes based on auth status

### 2.2 Environment Configuration
- JWT_SECRET must be set as an environment variable
- NEXT_PUBLIC_* variables for client-side auth configuration
- Proper secret management for production environments

## 3. FastAPI JWT Validation Research

### 3.1 Available Libraries
- `python-jose`: Popular for JWT operations in Python
- `cryptography`: More robust but more complex for JWT signing
- Built-in libraries may be sufficient for basic validation

### 3.2 Token Validation Process
- Extract Authorization header with "Bearer " prefix
- Verify JWT signature using shared secret
- Decode token payload to extract user identity
- Handle token expiration and invalid token scenarios

### 3.3 Middleware Implementation
- FastAPI provides dependency system for authentication
- Custom dependency that validates JWT can be injected into routes
- Exception handlers for consistent error responses

## 4. Security Considerations

### 4.1 Token Storage
- Options: localStorage, sessionStorage, cookies (httpOnly if possible)
- For SPA apps, in-memory or secure localStorage may be acceptable
- Consider token refresh mechanisms for better UX

### 4.2 Cross-Site Request Forgery (CSRF)
- JWT tokens in headers are generally not susceptible to CSRF
- Additional CSRF tokens may be overkill for JWT-based auth
- Secure transmission via HTTPS is essential

## 5. Statelessness Requirements

### 5.1 No Backend Sessions
- Authentication state must be contained in JWT tokens
- No server-side session storage
- User identity and permissions encoded in token payload
- Backend validation relies on token integrity and expiration

### 5.2 Token Payload Design
- Minimal user identity (user ID, email) to keep token size manageable
- Claims should not contain sensitive information
- Expiration times should balance security with user experience