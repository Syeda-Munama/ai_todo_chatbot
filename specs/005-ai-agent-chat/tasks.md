# Tasks: AI Agent & Chat Orchestration

**Input**: Design documents from `/specs/005-ai-agent-chat/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/chat-api.yaml

**Tests**: Test tasks included based on feature specification requirements for validation and verification.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Web app**: `backend/src/`, `backend/tests/` at repository root
- Paths follow the existing backend structure from plan.md

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and dependency setup

- [X] T001 Add OpenAI SDK to backend/requirements.txt with openai>=1.50.0 per research.md decision
- [X] T002 Create backend/src/agents directory structure per plan.md (agents/, agents/tools/)
- [X] T003 [P] Update backend/.env.example with OPENAI_API_KEY configuration placeholder

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T004 Create database migration script backend/migrations/create_conversation_tables.py with Conversation, Message, ToolCall tables per data-model.md
- [X] T005 Run migration script to create conversation tables in PostgreSQL database
- [X] T006 [P] Create Conversation entity in backend/src/models/conversation.py with id, user_id, openai_thread_id, created_at, updated_at per data-model.md
- [X] T007 [P] Create Message entity in backend/src/models/message.py with id, conversation_id, role, content, created_at, openai_message_id per data-model.md
- [X] T008 [P] Create ToolCall entity in backend/src/models/tool_call.py with id, message_id, tool_name, parameters, result, execution_duration_ms, created_at per data-model.md
- [X] T009 Update backend/src/models/__init__.py to export Conversation, Message, ToolCall entities
- [X] T010 [P] Create ChatRequest and ChatResponse schemas in backend/src/schemas/chat.py per contracts/chat-api.yaml
- [X] T011 [P] Create conversation_service.py in backend/src/services/ with get_or_create_conversation function
- [X] T012 Create message_service.py in backend/src/services/ with save_message and get_conversation_history functions
- [X] T013 [P] Create MCP tool adapter in backend/src/agents/tools/mcp_adapter.py with ToolRegistry class per research.md

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Chat-Based Task Management (Priority: P1) 🎯 MVP

**Goal**: Enable users to manage tasks through single-turn chat messages with AI agent invoking MCP tools

**Independent Test**: Send chat messages requesting task operations and verify agent correctly invokes MCP tools and returns accurate task state

### Tests for User Story 1

- [X] T014 [P] [US1] Create test_chat.py in backend/tests/api/ with test_new_conversation_success scenario
- [X] T015 [P] [US1] Create test_chat.py in backend/tests/api/ with test_add_task_via_chat scenario
- [X] T016 [P] [US1] Create test_chat.py in backend/tests/api/ with test_list_tasks_via_chat scenario
- [X] T017 [P] [US1] Create test_chat.py in backend/tests/api/ with test_complete_task_via_chat scenario
- [X] T018 [P] [US1] Create test_mcp_adapter.py in backend/tests/agents/ with test_tool_registry_get_openai_tools
- [X] T019 [P] [US1] Create test_mcp_adapter.py in backend/tests/agents/ with test_execute_add_task

### Implementation for User Story 1

- [X] T020 [US1] Implement get_or_create_conversation in backend/src/services/conversation_service.py to fetch existing or create new Conversation record per FR-006
- [X] T021 [US1] Implement save_message in backend/src/services/message_service.py to persist Message with role and content per FR-008
- [X] T022 [US1] Implement get_conversation_history in backend/src/services/message_service.py to fetch messages by conversation_id per FR-009
- [X] T023 [US1] Implement MCPToolRegistry.get_openai_tools in backend/src/agents/tools/mcp_adapter.py to expose 5 MCP tools as OpenAI functions per FR-012
- [X] T024 [US1] Implement MCPToolRegistry.execute in backend/src/agents/tools/mcp_adapter.py to call MCP tools with user_id injection per FR-014
- [X] T025 [US1] Create task_agent.py in backend/src/agents/ with create_assistant function to configure OpenAI Assistant with tools per research.md
- [X] T026 [US1] Implement create_openai_thread in backend/src/agents/task_agent.py to create OpenAI thread and return thread_id per research.md
- [X] T027 [US1] Implement run_agent_with_message in backend/src/agents/task_agent.py to submit user message and wait for completion per FR-011
- [X] T028 [US1] Implement handle_tool_calls in backend/src/agents/task_agent.py to execute MCP tools via adapter and submit results back to OpenAI per FR-013
- [X] T029 [US1] Create POST /api/{user_id}/chat endpoint in backend/src/api/chat.py with JWT authentication dependency per FR-001, FR-002
- [X] T030 [US1] Implement user_id extraction and validation in chat endpoint to match JWT user_id with path parameter per FR-003
- [X] T031 [US1] Implement message payload validation in chat endpoint to accept JSON with message field per FR-004
- [X] T032 [US1] Implement stateless request processing in chat endpoint with new database session per request per FR-005
- [X] T033 [US1] Implement tool_calls recording in chat endpoint to save ToolCall records for each MCP invocation per FR-015
- [X] T034 [US1] Add conversation_id association to ensure messages link to correct user's conversation per FR-007, FR-010
- [X] T035 [US1] Add error handling in chat endpoint for OpenAI API errors and MCP tool failures per edge cases
- [X] T036 [US1] Register chat router with FastAPI app in backend/src/main.py to expose /api/{user_id}/chat endpoint

**Checkpoint**: ✅ COMPLETE - User Story 1 is fully functional - users can send single-turn chat messages to manage tasks via AI agent

---

## Phase 4: User Story 2 - Multi-Turn Conversations with Context (Priority: P2)

**Goal**: Enable users to have multi-turn conversations where agent maintains context across message exchanges

**Independent Test**: Send sequence of related messages and verify agent remembers and references context from previous messages

### Tests for User Story 2

- [X] T037 [P] [US2] Create test_conversation_context.py in backend/tests/api/ with test_multi_turn_task_creation_and_update
- [X] T038 [P] [US2] Create test_conversation_context.py in backend/tests/api/ with test_agent_references_previous_messages
- [X] T039 [P] [US2] Create test_conversation_context.py in backend/tests/api/ with test_context_persists_across_requests

### Implementation for User Story 2

- [X] T040 [US2] Update run_agent_with_message in backend/src/agents/task_agent.py to include conversation history in OpenAI thread per acceptance scenario 1
- [X] T041 [US2] Implement conversation history formatting in backend/src/agents/task_agent.py to convert Messages to OpenAI message format per FR-009
- [X] T042 [US2] Update chat endpoint to fetch and pass conversation history when conversation_id is provided per acceptance scenario 2
- [X] T043 [US2] Implement message persistence for both user and assistant roles to maintain full audit trail per FR-008
- [X] T044 [US2] Update conversation.updated_at timestamp on each message to track conversation activity per data-model.md
- [X] T045 [US2] Add OpenAI message_id persistence to Message entity for API sync per data-model.md and research.md

**Checkpoint**: ✅ COMPLETE - User Stories 1 AND 2 both work independently - users can have multi-turn conversations with context

---

## Phase 5: User Story 3 - Tool Call Transparency & Error Handling (Priority: P3)

**Goal**: Provide users with clear feedback on tool operations and helpful error messages when operations fail

**Independent Test**: Trigger various error conditions and verify agent returns user-friendly error messages

### Tests for User Story 3

- [X] T046 [P] [US3] Create test_error_handling.py in backend/tests/api/ with test_task_not_found_error_message
- [X] T047 [P] [US3] Create test_error_handling.py in backend/tests/api/ with test_validation_error_formatting
- [X] T048 [P] [US3] Create test_error_handling.py in backend/tests/api/ with test_authentication_error_message
- [X] T049 [P] [US3] Create test_tool_transparency.py in backend/tests/api/ with test_tool_calls_returned_in_response

### Implementation for User Story 3

- [X] T050 [US3] Implement MCP error formatting in backend/src/agents/tools/mcp_adapter.py to convert tool errors to user-friendly messages per acceptance scenario 2
- [X] T051 [US3] Update chat endpoint response to include tool_calls array with tool_name, parameters, and result per contracts/chat-api.yaml
- [X] T052 [US3] Implement error response handling for OpenAI API rate limits (429) with user-friendly retry message per edge cases
- [X] T053 [US3] Implement error response handling for OpenAI API service unavailable (503) with user-friendly message per edge cases
- [X] T054 [US3] Implement error response handling for MCP tool timeouts with user-friendly timeout message per edge cases
- [X] T055 [US3] Add tool call confirmation messages in agent instructions to explain actions taken per acceptance scenario 1
- [X] T056 [US3] Implement JWT expiration detection in chat endpoint with re-authentication message per acceptance scenario 4
- [X] T057 [US3] Add validation error handling for empty messages or out-of-scope requests per edge cases

**Checkpoint**: ✅ COMPLETE - All user stories are independently functional - users get transparent tool feedback and helpful error messages

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [X] T058 [P] Add input sanitization in chat endpoint to prevent prompt injection attacks per FR-023 and edge cases
- [X] T059 [P] Implement conversation history limit check to prevent exceeding OpenAI context window per edge cases
- [X] T060 [P] Add OpenAI API call timeout configuration in backend/src/config/settings.py to prevent hanging requests
- [X] T061 [P] Create database indexes on conversation and message tables for query performance per data-model.md
- [X] T062 [P] Add logging for conversation lifecycle events (create, update) in backend/src/services/conversation_service.py
- [X] T063 [P] Add logging for tool call execution in backend/src/agents/tools/mcp_adapter.py
- [X] T064 [P] Add health check endpoint /api/health to verify OpenAI API connectivity and database connection
- [X] T065 Update backend/requirements.txt with pinned openai version after testing per research.md
- [X] T066 Create README in backend/src/agents/ documenting agent setup, tool registration, and troubleshooting

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Story 1 (Phase 3)**: Depends on Foundational phase - BLOCKS US2 and US3 (MVP requires chat endpoint)
- **User Story 2 (Phase 4)**: Depends on Foundational + US1 completion (builds on chat endpoint)
- **User Story 3 (Phase 5)**: Depends on Foundational + US1 completion (can proceed in parallel with US2)
- **Polish (Phase 6)**: Depends on all user stories being complete

### Parallel Execution Opportunities

**Phase 1 (Setup)**: T002 and T003 can run in parallel (different directories)

**Phase 2 (Foundational)**: T006, T007, T008 can run in parallel (different entity files)
T010, T011, T013 can run in parallel (different service files)

**Phase 3 (US1 Tests)**: T014-T019 can run in parallel (different test files)
**Phase 3 (US1 Models)**: T020, T021 can run in parallel after foundation
**Phase 3 (US1 Services)**: T022, T023, T024 can run in parallel after T020-T021

**Phase 4 (US2 Tests)**: T037-T039 can run in parallel
**Phase 4 (US2 Implementation)**: T040, T042, T044 can run in parallel after US1

**Phase 5 (US3 Tests)**: T046-T049 can run in parallel
**Phase 5 (US3 Implementation)**: T050, T051, T053-T057 can run in parallel after US1

**Phase 6 (Polish)**: T058-T064 can run in parallel (different files/concerns)

---

## Independent Test Criteria

### User Story 1 (P1 - MVP)
**Can be fully tested by**: Sending a chat message "Show me my tasks" and verifying:
1. Agent calls list_tasks MCP tool
2. Response includes task list from MCP tool result
3. Conversation and message records created in database
4. Tool call recorded in ToolCalls table

### User Story 2 (P2)
**Can be fully tested by**: Sending two messages in sequence "Add task: Buy groceries" then "Add description: milk, eggs" and verifying:
1. Agent creates task on first message
2. Agent updates same task on second message (not create new task)
3. Conversation history shows both messages
4. Agent references context from previous message

### User Story 3 (P3)
**Can be fully tested by**: Sending "Mark non-existent task as done" and verifying:
1. Agent calls complete_task with invalid task_id
2. Agent returns user-friendly error message
3. Response includes helpful suggestion ("Would you like me to list your current tasks?")
4. Tool call shows error result in tool_calls array

---

## Implementation Strategy

### MVP Scope (Recommended Starting Point)

**MVP = User Story 1 (Phase 3) only**

This provides:
- ✅ Chat endpoint accepting user messages
- ✅ AI agent that can invoke MCP tools
- ✅ Single-turn task management (create, list, complete, update, delete)
- ✅ Basic error handling
- ✅ Conversation and message persistence
- ✅ Tool call audit trail

**Value**: Users can manage tasks entirely through chat without UI controls

### Incremental Delivery

**After MVP**, add features in priority order:

1. **Add User Story 2** (multi-turn conversations) - Enables complex workflows
2. **Add User Story 3** (transparency & error handling) - Improves UX
3. **Add Polish phase** optimizations - Performance, logging, health checks

Each increment is independently testable and delivers user value.

---

## Total Task Count

- **Phase 1 (Setup)**: 3 tasks
- **Phase 2 (Foundational)**: 10 tasks
- **Phase 3 (US1 - MVP)**: 23 tasks (6 tests + 17 implementation)
- **Phase 4 (US2)**: 9 tasks (3 tests + 6 implementation)
- **Phase 5 (US3)**: 12 tasks (4 tests + 8 implementation)
- **Phase 6 (Polish)**: 9 tasks

**Total**: 66 tasks

**Parallel Opportunities**: ~30% of tasks can run in parallel within their phases

**Estimated MVP Effort**: 36 tasks (Setup + Foundational + US1) = core chat functionality

---

**Format Validation**: ✅ All tasks follow required checklist format (checkbox, ID, labels, file paths)
