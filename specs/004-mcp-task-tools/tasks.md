# Tasks: MCP Server & Task Tools for Todo AI Chatbot

**Input**: Design documents from `/specs/004-mcp-task-tools/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: Integration tests included for validating MCP server functionality and user story acceptance criteria.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Web application**: `backend/src/`, `backend/tests/`
- Paths shown below follow the plan.md structure

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and dependency setup

- [X] T001 Update backend/requirements.txt to add MCP SDK (mcp>=0.1.0) and pytest-asyncio>=0.23.0
- [X] T002 [P] Create backend/src/mcp/ directory structure for MCP server implementation
- [X] T003 [P] Create backend/tests/mcp/ directory structure for MCP tests

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T004 Create ToolInvocationLog SQLModel entity in backend/src/models/tool_invocation_log.py with id, timestamp, user_id, tool_name, parameters (JSON), result (JSON), error, execution_duration_ms fields
- [X] T005 [P] Create backend/src/mcp/responses.py with success_response() and error_response() helper functions for structured JSON responses
- [X] T006 [P] Create backend/src/mcp/logging.py with log_tool_invocation() context manager for audit trail
- [X] T007 Create backend/migrations/create_tool_invocation_log.py migration script to create ToolInvocationLog table in database
- [X] T008 Run migration to create ToolInvocationLog table and verify table exists with all required indexes
- [X] T009 Create backend/src/mcp/server.py MCP server initialization with stdio transport using official MCP SDK
- [X] T010 Implement tool registration decorator pattern in backend/src/mcp/server.py for registering 5 task tools (add_task, list_tasks, complete_task, update_task, delete_task)

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 6 - MCP Server Discovery & Connection (Priority: P1) 🎯 MVP Infrastructure

**Goal**: Establish MCP server connectivity and tool discovery for all subsequent user stories

**Independent Test**: Connect a standard MCP client to the server and verify tools are discoverable via MCP protocol handshake

### Tests for User Story 6

- [X] T011 [P] [US6] Create backend/tests/mcp/test_mcp_server.py with test_mcp_server_starts() verifying server starts without errors
- [X] T012 [P] [US6] Create backend/tests/mcp/test_mcp_server.py with test_tool_discovery() verifying tools/list returns all 5 tools with complete schemas
- [X] T013 [P] [US6] Create backend/tests/mcp/test_mcp_server.py with test_concurrent_connections() verifying multiple clients can connect without state bleeding

### Implementation for User Story 6

- [X] T014 [US6] Implement MCP server startup logic in backend/src/mcp/server.py with stdio transport and proper error handling
- [X] T015 [US6] Implement tool schema registration in backend/src/mcp/server.py exposing complete parameter definitions for all 5 tools
- [X] T016 [US6] Implement connection lifecycle management in backend/src/mcp/server.py handling client connect/disconnect gracefully

**Checkpoint**: MCP server is discoverable and connectable - all tool foundations ready

---

## Phase 4: User Story 1 - AI Agent Creates Tasks (Priority: P1) 🎯 MVP Core

**Goal**: Enable AI agents to create new tasks on behalf of users

**Independent Test**: Invoke add_task tool with valid parameters and verify task is persisted in database with correct user ownership

### Tests for User Story 1

- [X] T017 [P] [US1] Create backend/tests/mcp/test_tools.py with test_add_task_success() verifying task creation with valid parameters returns success response with task_id
- [X] T018 [P] [US1] Create backend/tests/mcp/test_tools.py with test_add_task_validation_error() verifying missing title parameter returns structured validation error
- [X] T019 [P] [US1] Create backend/tests/mcp/test_tools.py with test_add_task_user_not_found() verifying invalid user_id returns user not found error

### Implementation for User Story 1

- [X] T020 [P] [US1] Create backend/src/mcp/tools/add_task.py with add_task() tool function accepting user_id, title, description parameters
- [X] T021 [US1] Implement user_id validation in backend/src/mcp/tools/add_task.py verifying user exists in database before task creation
- [X] T022 [US1] Implement title validation in backend/src/mcp/tools/add_task.py checking non-empty and max length 255 characters
- [X] T023 [US1] Implement task creation logic in backend/src/mcp/tools/add_task.py using SQLModel to create Task with user_id ownership and timestamps
- [X] T024 [US1] Implement tool invocation logging in backend/src/mcp/tools/add_task.py using log_tool_invocation() context manager
- [X] T025 [US1] Register add_task tool in backend/src/mcp/server.py with @mcp_server.tool() decorator and complete schema

**Checkpoint**: Task creation works end-to-end - agents can create tasks for users

---

## Phase 5: User Story 2 - AI Agent Lists User Tasks (Priority: P1) 🎯 MVP Core

**Goal**: Enable AI agents to retrieve all tasks for a specific user with enforced user isolation

**Independent Test**: Invoke list_tasks with valid user_id and verify all tasks belonging to that user are returned with no cross-user leakage

### Tests for User Story 2

- [X] T026 [P] [US2] Create backend/tests/mcp/test_tools.py with test_list_tasks_success() verifying returns all tasks owned by user
- [X] T027 [P] [US2] Create backend/tests/mcp/test_tools.py with test_list_tasks_empty() verifying returns empty list (not error) when user has no tasks
- [X] T028 [P] [US2] Create backend/tests/mcp/test_security.py with test_cross_user_data_leakage() verifying User A cannot see User B's tasks

### Implementation for User Story 2

- [X] T029 [P] [US2] Create backend/src/mcp/tools/list_tasks.py with list_tasks() tool function accepting user_id and optional status_filter parameters
- [X] T030 [US2] Implement user isolation enforcement in backend/src/mcp/tools/list_tasks.py filtering Task query by user_id at database level
- [X] T031 [US2] Implement status filtering logic in backend/src/mcp/tools/list_tasks.py supporting all/active/completed filter values
- [X] T032 [US2] Implement task retrieval logic in backend/src/mcp/tools/list_tasks.py using SQLModel select with user_id filter
- [X] T033 [US2] Implement tool invocation logging in backend/src/mcp/tools/list_tasks.py using log_tool_invocation() context manager
- [X] T034 [US2] Register list_tasks tool in backend/src/mcp/server.py with @mcp_server.tool() decorator and complete schema

**Checkpoint**: Task listing works with user isolation - MVP (creation + listing) is now functional

---

## Phase 6: User Story 3 - AI Agent Completes Tasks (Priority: P2)

**Goal**: Enable AI agents to mark tasks as completed with ownership validation

**Independent Test**: Invoke complete_task with valid user_id and task_id, then verify task status changes to completed and persists across list calls

### Tests for User Story 3

- [X] T035 [P] [US3] Create backend/tests/mcp/test_tools.py with test_complete_task_success() verifying task marked as completed with valid ownership
- [X] T036 [P] [US3] Create backend/tests/mcp/test_tools.py with test_complete_task_not_found() verifying non-existent task_id returns 404 error
- [X] T037 [P] [US3] Create backend/tests/mcp/test_security.py with test_complete_task_ownership_validation() verifying cannot complete another user's task

### Implementation for User Story 3

- [X] T038 [P] [US3] Create backend/src/mcp/tools/complete_task.py with complete_task() tool function accepting user_id and task_id parameters
- [X] T039 [US3] Implement ownership validation in backend/src/mcp/tools/complete_task.py verifying task.user_id == provided user_id
- [X] T040 [US3] Implement task completion logic in backend/src/mcp/tools/complete_task.py setting completed=True and updating updated_at timestamp
- [X] T041 [US3] Implement idempotent behavior in backend/src/mcp/tools/complete_task.py returning success if already completed
- [X] T042 [US3] Implement tool invocation logging in backend/src/mcp/tools/complete_task.py using log_tool_invocation() context manager
- [X] T043 [US3] Register complete_task tool in backend/src/mcp/server.py with @mcp_server.tool() decorator and complete schema

**Checkpoint**: Task completion works with ownership validation - CRUD operations now complete (C, R, U)

---

## Phase 7: User Story 4 - AI Agent Updates Tasks (Priority: P2)

**Goal**: Enable AI agents to modify task title and/or description with ownership validation

**Independent Test**: Invoke update_task with modified field values, then retrieve task via list_tasks to verify changes persist

### Tests for User Story 4

- [X] T044 [P] [US4] Create backend/tests/mcp/test_tools.py with test_update_task_success() verifying task title and description updated successfully
- [X] T045 [P] [US4] Create backend/tests/mcp/test_tools.py with test_update_task_validation_error() verifying empty title returns validation error
- [X] T046 [P] [US4] Create backend/tests/mcp/test_security.py with test_update_task_ownership_validation() verifying cannot update another user's task

### Implementation for User Story 4

- [X] T047 [P] [US4] Create backend/src/mcp/tools/update_task.py with update_task() tool function accepting user_id, task_id, title, description parameters
- [X] T048 [US4] Implement ownership validation in backend/src/mcp/tools/update_task.py verifying task.user_id == provided user_id
- [X] T049 [US4] Implement partial update logic in backend/src/mcp/tools/update_task.py updating only provided fields (title or description)
- [X] T050 [US4] Implement field validation in backend/src/mcp/tools/update_task.py checking title non-empty if provided
- [X] T051 [US4] Implement tool invocation logging in backend/src/mcp/tools/update_task.py using log_tool_invocation() context manager
- [X] T052 [US4] Register update_task tool in backend/src/mcp/server.py with @mcp_server.tool() decorator and complete schema

**Checkpoint**: Task updates work - all CRUD operations now fully functional

---

## Phase 8: User Story 5 - AI Agent Deletes Tasks (Priority: P3)

**Goal**: Enable AI agents to permanently delete tasks with ownership validation

**Independent Test**: Invoke delete_task with valid parameters, then verify task no longer appears in list results

### Tests for User Story 5

- [X] T053 [P] [US5] Create backend/tests/mcp/test_tools.py with test_delete_task_success() verifying task permanently removed from database
- [X] T054 [P] [US5] Create backend/tests/mcp/test_tools.py with test_delete_task_not_found() verifying non-existent task_id returns 404 error
- [X] T055 [P] [US5] Create backend/tests/mcp/test_security.py with test_delete_task_ownership_validation() verifying cannot delete another user's task

### Implementation for User Story 5

- [X] T056 [P] [US5] Create backend/src/mcp/tools/delete_task.py with delete_task() tool function accepting user_id and task_id parameters
- [X] T057 [US5] Implement ownership validation in backend/src/mcp/tools/delete_task.py verifying task.user_id == provided user_id
- [X] T058 [US5] Implement task deletion logic in backend/src/mcp/tools/delete_task.py using session.delete() and commit
- [X] T059 [US5] Implement tool invocation logging in backend/src/mcp/tools/delete_task.py using log_tool_invocation() context manager
- [X] T060 [US5] Register delete_task tool in backend/src/mcp/server.py with @mcp_server.tool() decorator and complete schema

**Checkpoint**: Task deletion works - all 5 task management tools fully implemented

---

## Phase 9: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [X] T061 [P] Create backend/tests/mcp/test_performance.py with test_p95_latency() verifying all tools complete in under 500ms (p95)
- [X] T062 [P] Create backend/tests/mcp/test_performance.py with test_concurrent_invocations() verifying 100 concurrent tool invocations without degradation
- [X] T063 [P] Add error handling for database connection failures in all tool files (add_task.py, list_tasks.py, complete_task.py, update_task.py, delete_task.py)
- [X] T064 [P] Add input sanitization for special characters and Unicode in task titles and descriptions across all tools
- [X] T065 Verify statelessness by restarting MCP server and confirming tasks persist (manual validation in test_validation.py)
- [X] T066 Verify determinism by replaying tool invocations from ToolInvocationLog and confirming same results (manual validation in test_validation.py)
- [X] T067 Update backend/requirements.txt with locked dependency versions for production readiness
- [X] T068 Create comprehensive README in backend/src/mcp/ documenting tool usage, examples, and troubleshooting

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Story 6 (Phase 3)**: Depends on Foundational phase - BLOCKS all other user stories (MCP server infrastructure)
- **User Story 1 (Phase 4)**: Depends on Foundational + US6 completion - BLOCKS US2 (MVP requires creation + listing)
- **User Story 2 (Phase 5)**: Depends on Foundational + US6 completion - Can proceed in parallel with US1 after US6
- **User Story 3 (Phase 6)**: Depends on US1 and US2 completion (needs tasks to exist and be listable)
- **User Story 4 (Phase 7)**: Depends on US1 and US2 completion (can proceed in parallel with US3)
- **User Story 5 (Phase 8)**: Depends on US1 and US2 completion (can proceed in parallel with US3 and US4)
- **Polish (Phase 9)**: Depends on all user stories being complete

### User Story Dependencies

- **User Story 6 (MCP Server)**: Must complete first - provides infrastructure for all tools
- **User Story 1 (Create Tasks)**: Can start after US6 - creates data for other stories
- **User Story 2 (List Tasks)**: Can start after US6 - independent of US1 but both needed for MVP
- **User Story 3 (Complete Tasks)**: Requires US1 (tasks to exist) and US2 (to verify completion)
- **User Story 4 (Update Tasks)**: Requires US1 (tasks to exist) - can run parallel with US3
- **User Story 5 (Delete Tasks)**: Requires US1 (tasks to exist) - can run parallel with US3 and US4

### Within Each User Story

- Tests [P] marked tasks can run in parallel within same story
- Tool implementations depend on tests being defined first (TDD pattern)
- Tool registration depends on tool implementation completion
- Story complete when all tasks in that phase are done

### Parallel Opportunities

- **Setup Phase**: T002 and T003 can run in parallel
- **Foundational Phase**: T005 and T006 can run in parallel
- **User Story Tests**: All [P] marked test tasks within each story can run in parallel
- **User Story 3, 4, 5**: Can be worked on in parallel by different team members (after US1 and US2 complete)
- **Performance Tests**: T061 and T062 can run in parallel
- **Error Handling**: T063 and T064 can run in parallel

---

## Parallel Example: User Story 1 (AI Agent Creates Tasks)

```bash
# Launch all tests for User Story 1 together:
Task: "Create test_add_task_success() in backend/tests/mcp/test_tools.py"
Task: "Create test_add_task_validation_error() in backend/tests/mcp/test_tools.py"
Task: "Create test_add_task_user_not_found() in backend/tests/mcp/test_tools.py"

# Then launch implementation tasks:
Task: "Create add_task.py with add_task() function in backend/src/mcp/tools/add_task.py"
```

---

## Implementation Strategy

### MVP First (User Stories 6, 1, 2 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational
3. Complete Phase 3: User Story 6 (MCP Server)
4. Complete Phase 4: User Story 1 (Create Tasks)
5. Complete Phase 5: User Story 2 (List Tasks)
6. **STOP and VALIDATE**: Test MVP independently (agents can create and list tasks)
7. Deploy/demo if ready

**MVP Scope**: MCP server + add_task + list_tasks = Core task management workflow

### Incremental Delivery

1. Foundation → MVP ready (US6 + US1 + US2)
2. Add US3 (complete_task) → Task lifecycle complete
3. Add US4 (update_task) → Full CRUD functionality
4. Add US5 (delete_task) → Complete task management
5. Polish → Production-ready

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational + US6 together
2. Once US6 complete:
   - Developer A: User Story 1 (add_task)
   - Developer B: User Story 2 (list_tasks)
3. Once US1 and US2 complete:
   - Developer A: User Story 3 (complete_task)
   - Developer B: User Story 4 (update_task)
   - Developer C: User Story 5 (delete_task)
4. Stories complete and integrate independently

---

## Notes

- [P] tasks = different files, no dependencies, safe to parallelize
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- US6 (MCP Server) MUST complete first - provides infrastructure
- US1 and US2 together form the MVP (create + list)
- US3, US4, US5 can be developed in parallel after MVP
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Invoke specialized review agents after implementation:
  - neon-db-reviewer after T004, T007, T008
  - protected-route-reviewer after T010, T025, T034, T043, T052, T060
  - security-code-reviewer after T028, T037, T046, T055
- All 68 tasks follow strict checklist format with checkboxes, IDs, and file paths
