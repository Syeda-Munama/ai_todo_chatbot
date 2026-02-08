# Tasks: Backend API & Data Layer for Todo Web App

## Task Dependencies
- T001, T002 must complete before User Story phases
- [US1] tasks must complete before [US2], [US3], [US4] tasks
- [US2] tasks must complete before [US3], [US4] tasks
- [US3] tasks must complete before [US4] tasks

## Phase 1: Setup

### Project Initialization
- [ ] T001 Create backend project structure with proper directory hierarchy
- [X] T002 Create requirements.txt with FastAPI, SQLModel, Neon PostgreSQL dependencies

## Phase 2: Foundational Components

### Database Foundation
- [X] T003 [P] Implement Task model in backend/src/models/task.py following data-model.md specification
- [X] T004 [P] Implement database session management in backend/src/database/session.py
- [X] T005 [P] Configure Neon PostgreSQL connection with SQLModel in backend/src/database/engine.py

### Authentication Integration
- [X] T006 [P] Implement JWT validation dependency in backend/src/api/deps.py using existing auth system
- [ ] T007 [P] Create user identity extraction from JWT in backend/src/auth/jwt_handler.py (extend existing)

## Phase 3: User Story 1 - Create New Tasks (Priority: P1)

**Goal**: Enable logged-in users to create new tasks in their personal todo list

**Independent Test**: Can be fully tested by creating a new task with a title and verifying it is stored in the database with the correct user ID and initial status. This provides immediate value by allowing users to begin populating their todo list.

**Acceptance Scenarios**:
1. Given user is authenticated with valid JWT token, When user sends POST request to /api/v1/tasks with valid task data, Then new task is created with user_id set to authenticated user and returns 201 Created status
2. Given user is not authenticated, When user sends POST request to /api/v1/tasks, Then system returns 401 Unauthorized status

### Task Implementation
- [X] T008 [US1] Create Task request/response schemas in backend/src/schemas/task.py
- [X] T009 [US1] Implement POST /api/v1/tasks endpoint in backend/src/api/tasks.py
- [X] T010 [US1] Validate task creation with proper authentication in POST endpoint
- [X] T011 [US1] Verify user ID is set from JWT in task creation process

## Phase 4: User Story 2 - View Personal Tasks (Priority: P1)

**Goal**: Enable logged-in users to see their personal todo list with only tasks that belong to the authenticated user

**Independent Test**: Can be fully tested by creating multiple tasks for one user, authenticating as that user, and verifying only their tasks are returned. This provides immediate value by enabling users to view their personal todo list.

**Acceptance Scenarios**:
1. Given user has multiple tasks in the system, When user makes GET request to /api/v1/tasks with valid authentication, Then only tasks belonging to the authenticated user are returned with 200 OK status
2. Given user has no tasks, When user makes GET request to /api/v1/tasks, Then empty list is returned with 200 OK status

### Task Implementation
- [X] T012 [US2] Implement GET /api/v1/tasks endpoint in backend/src/api/tasks.py
- [X] T013 [US2] Implement user-based filtering for task retrieval
- [X] T014 [US2] Test task listing functionality with multiple user scenarios

## Phase 5: User Story 3 - Update Task Status (Priority: P2)

**Goal**: Enable logged-in users to mark their tasks as completed or incomplete by toggling the completion status

**Independent Test**: Can be fully tested by creating a task for a user, authenticating as that user, updating the task's completion status, and verifying the change is persisted. This provides value by allowing users to track task completion.

**Acceptance Scenarios**:
1. Given user owns a specific task, When user sends PATCH request to /api/v1/tasks/{id}/complete with valid authentication, Then task completion status is toggled and returns 200 OK status
2. Given user attempts to update another user's task, When user sends PATCH request to /api/v1/tasks/{id}/complete, Then system returns 403 Forbidden status

### Task Implementation
- [X] T015 [US3] Implement PATCH /api/v1/tasks/{id}/complete endpoint in backend/src/api/tasks.py
- [X] T016 [US3] Implement task ownership validation for completion toggle
- [X] T017 [US3] Create task completion toggle functionality with proper validation

## Phase 6: User Story 4 - Manage Individual Tasks (Priority: P3)

**Goal**: Enable logged-in users to view, update, or delete individual tasks within their own data boundary

**Independent Test**: Can be fully tested by creating a task for a user, authenticating as that user, performing read/update/delete operations on the task, and verifying correct behavior. This provides value by enabling comprehensive task management.

**Acceptance Scenarios**:
1. Given user owns a specific task, When user makes GET request to /api/v1/tasks/{id}, Then task details are returned with 200 OK status
2. Given user attempts to access another user's task, When user makes GET request to /api/v1/tasks/{id}, Then system returns 404 Not Found status

### Task Implementation
- [X] T018 [US4] Implement GET /api/v1/tasks/{id} endpoint in backend/src/api/tasks.py
- [X] T019 [US4] Implement PUT /api/v1/tasks/{id} endpoint for full updates
- [X] T020 [US4] Implement PATCH /api/v1/tasks/{id} endpoint for partial updates
- [X] T021 [US4] Implement DELETE /api/v1/tasks/{id} endpoint with ownership validation
- [X] T022 [US4] Implement comprehensive ownership checks across all individual task operations

## Phase 7: Validation & Error Handling

### Security & Validation
- [X] T023 Validate cross-user access prevention with proper 404/403 responses
- [X] T024 Implement proper HTTP status codes across all endpoints
- [X] T025 Test JWT expiration and invalid token handling
- [X] T026 Validate request data with proper error responses
- [X] T027 Test malformed request data handling for task creation

### Testing & Integration
- [X] T028 Create integration tests for User Story 1 functionality
- [X] T029 Create integration tests for User Story 2 functionality
- [X] T030 Create integration tests for User Story 3 functionality
- [X] T031 Create integration tests for User Story 4 functionality
- [X] T032 Run full test suite to verify all functionality

## Implementation Strategy

### MVP Scope (User Story 1 Only)
1. T001-T007: Setup foundational components
2. T008-T011: Complete task creation functionality
3. Verify acceptance scenarios for User Story 1 work properly

### Incremental Delivery
- Complete each user story phase completely before moving to the next
- Test each user story independently to ensure it's fully functional
- Validate security requirements at each phase

### Parallel Execution Opportunities
- T003, T004, T005 can run in parallel (different files)
- T006, T007 can run in parallel (different files)
- Within each user story, schema and endpoint creation can be parallelized