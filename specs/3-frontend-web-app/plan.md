# Implementation Plan: Frontend Web Application for Todo Web App

**Branch**: `3-frontend-web-app` | **Date**: 2026-02-06 | **Spec**: [specs/3-frontend-web-app/spec.md](specs/3-frontend-web-app/spec.md)
**Input**: Feature specification from `/specs/3-frontend-web-app/spec.md`

**Note**: This template is filled in by the `/sp.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

Implementation of a responsive, authenticated Next.js frontend that consumes the secured REST API. The system will provide user signup/login functionality with JWT token management, task management interface with full CRUD capabilities, and proper authorization controls to ensure users can only see and modify their own tasks.

## Technical Context

**Language/Version**: TypeScript for Next.js frontend
**Primary Dependencies**: Next.js 16+, React 19+, Better Auth, Tailwind CSS
**Storage**: Browser storage (localStorage/cookies) for JWT tokens
**Testing**: Jest and React Testing Library for frontend testing
**Target Platform**: Web application (Next.js frontend consuming REST API)
**Project Type**: Web frontend consuming external API
**Performance Goals**: Fast page loads (<2s), responsive UI with 60fps interactions
**Constraints**: All data operations via REST API, JWT token in authorization header, responsive design for mobile and desktop
**Scale/Scope**: Single-page application, multi-environment support (dev/staging/prod)

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

**Compliance Verification:**
- ✅ Spec-first: Implementation derived from approved spec (specs/3-frontend-web-app/spec.md)
- ✅ Security: JWT authentication required on every API request, user data isolation enforced
- ✅ Deterministic: Following established patterns from existing codebase
- ✅ Zero manual: Plan generated via agent workflow
- ✅ Separation of Concerns: Clear boundaries between auth, data, and UI layers
- ✅ Error Handling: Proper error handling specified in requirements
- ✅ Tech Stack: Using required Next.js, TypeScript, Tailwind CSS stack

**Security Requirements (from Constitution):**
- All API endpoints must have JWT authentication enforced
- Task ownership must be validated on every backend operation
- User data isolation must be enforced at frontend display level
- All user input must be validated and sanitized
- NextJS App Router reviewer agent must be invoked after component implementations

## Project Structure

### Documentation (this feature)

```text
specs/3-frontend-web-app/
├── plan.md              # This file (/sp.plan command output)
├── research.md          # Phase 0 output (/sp.plan command)
├── data-model.md        # Phase 1 output (/sp.plan command)
├── quickstart.md        # Phase 1 output (/sp.plan command)
├── contracts/           # Phase 1 output (/sp.plan command)
└── tasks.md             # Phase 2 output (/sp.tasks command - NOT created by /sp.plan)
```

### Source Code (repository root)

```text
frontend/
├── src/
│   ├── app/                 # Next.js App Router pages
│   │   ├── layout.tsx       # Root layout
│   │   ├── page.tsx         # Home page
│   │   ├── sign-in/         # Sign in page
│   │   │   └── page.tsx
│   │   ├── sign-up/         # Sign up page
│   │   │   └── page.tsx
│   │   ├── dashboard/       # Dashboard page (protected)
│   │   │   └── page.tsx
│   │   └── tasks/           # Tasks page (protected)
│   │       └── page.tsx
│   ├── components/          # React components
│   │   ├── auth/            # Authentication UI components
│   │   │   ├── LoginForm.tsx
│   │   │   ├── SignUpForm.tsx
│   │   │   └── ProtectedRoute.tsx
│   │   ├── tasks/           # Task management components
│   │   │   ├── TaskList.tsx
│   │   │   ├── TaskItem.tsx
│   │   │   ├── TaskForm.tsx
│   │   │   └── TaskCard.tsx
│   │   └── ui/              # General UI components
│   │       ├── Button.tsx
│   │       ├── Input.tsx
│   │       └── Card.tsx
│   ├── lib/                 # Utilities and helpers
│   │   ├── auth.ts          # Auth utilities and context
│   │   ├── api.ts           # API client and service functions
│   │   └── types.ts         # Type definitions
│   ├── hooks/               # Custom React hooks
│   │   ├── useAuth.ts       # Authentication state hook
│   │   └── useTasks.ts      # Task management hook
│   └── styles/              # Global styles
│       └── globals.css      # Tailwind CSS configuration
├── public/                  # Static assets
│   ├── favicon.ico
│   └── images/
└── tests/                   # Test files
    ├── components/
    │   ├── auth/
    │   └── tasks/
    └── pages/
        └── dashboard.test.tsx
```

**Structure Decision**: The project follows Next.js App Router best practices with clear separation between UI components, authentication logic, API clients, and data management hooks. The structure supports the required user authentication flow and task management functionality.

## Phase 0: Research & Architecture

### 0.1 Next.js 16+ App Router Patterns Research
- Investigate best practices for Next.js App Router with authentication
- Understand server components vs client components for auth state
- Research proper routing patterns for protected routes
- Document folder structure and component organization patterns

### 0.2 Better Auth Integration Research
- Study Better Auth integration with Next.js App Router
- Understand client vs server-side authentication patterns
- Research best practices for token storage and retrieval
- Document proper configuration for JWT handling

### 0.3 API Client Layer Patterns Research
- Investigate best practices for centralized API communication in Next.js
- Research patterns for injecting JWT tokens in headers
- Study error handling strategies for API calls
- Document approaches for handling 401/403 responses

### 0.4 Responsive UI Design Patterns Research
- Research Tailwind CSS responsive design patterns
- Understand mobile-first vs desktop-first approaches
- Study accessibility best practices for task management interfaces
- Document UI component patterns for task CRUD operations

## Phase 1: Design & Contracts

### 1.1 Data Model Design
- Define TypeScript interfaces for User, Task, and AuthToken entities
- Design validation rules matching functional requirements
- Plan state management for authentication and tasks
- Create type definitions for API responses

### 1.2 API Contract Design
- Define API client interface with proper error handling
- Create service functions for all required API operations
- Specify request/response models for all endpoints
- Document error response handling patterns

### 1.3 Component Architecture Design
- Design reusable UI components for authentication flow
- Plan component hierarchy for task management interface
- Define state management patterns for user and task data
- Create responsive layout designs for desktop and mobile

### 1.4 Security & Authentication Contract
- Define JWT token storage and retrieval patterns
- Document protected route implementation strategies
- Specify authentication state management across page navigations
- Create security-focused test scenarios

## Phase 2: Implementation Tasks

### 2.1 Frontend Project Setup
- Configure Next.js 16+ with App Router
- Set up Tailwind CSS styling
- Create basic project structure and layout
- Configure environment variables for API endpoints

### 2.2 Authentication UI Integration
- Implement signup and signin forms with Better Auth
- Create protected route component with proper redirection
- Handle authenticated vs unauthenticated states
- Implement JWT token management in browser

### 2.3 API Client Layer Implementation
- Create centralized API client with JWT token injection
- Implement error handling for 401, 403, and network errors
- Create service functions for all task operations
- Implement proper loading and error states

### 2.4 Task Management Interface Implementation
- Create task list UI with fetching logic
- Implement create, edit, delete, and completion toggle interfaces
- Handle empty and loading states appropriately
- Ensure UI updates reflect API responses immediately

### 2.5 State & UX Management
- Implement consistent UI state management after mutations
- Prevent stale or unauthorized data display
- Add graceful error messaging
- Implement responsive design for all components

### 2.6 Validation & Testing
- Test full user flow: login → manage tasks → logout
- Verify user data isolation between different accounts
- Validate behavior with expired or missing JWT tokens
- Conduct accessibility and responsive design validation

## Complexity Tracking

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| Multi-layer architecture | Need clear separation between components, API, and auth layers for maintainability | Single-file approach would be difficult to test and maintain |
| TypeScript interfaces | Required by project constitution for type safety | Plain JavaScript would violate type safety requirements |
| Server Components for auth | Next.js App Router pattern for efficient rendering | Client components everywhere would reduce performance |