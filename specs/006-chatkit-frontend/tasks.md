# Tasks: ChatKit Frontend for Todo AI Chatbot

**Input**: Design documents from `/specs/006-chatkit-frontend/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/chat-api.yaml, quickstart.md

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Frontend app**: `frontend/app/` at repository root
- **Frontend components**: `frontend/components/chat/` for chat-specific components
- **Frontend hooks**: `frontend/hooks/` for custom React hooks
- **Frontend lib**: `frontend/lib/` for utilities and types
- Paths follow the existing Next.js 16+ App Router structure from plan.md

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and dependency setup

- [X] T001 Add Vercel AI SDK to frontend/package.json with ai@latest per research.md decision
- [X] T002 Create frontend/components/chat/ directory structure per plan.md for chat components
- [X] T003 Create frontend/hooks/ directory for custom React hooks per plan.md
- [X] T004 Create frontend/lib/ directory for chat utilities and TypeScript types per plan.md

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T005 [P] Create TypeScript type definitions in frontend/lib/chat.ts with ChatMessage, ToolCallInfo interfaces per data-model.md ✅
- [X] T006 [P] Create useChatPersistence custom hook in frontend/hooks/use-chat-persistence.ts to manage conversation_id in localStorage per data-model.md and plan.md ✅
- [X] T007 [P] Create Next.js API route proxy in frontend/app/api/chat/proxy/route.ts to handle JWT validation and backend calls per plan.md Section 1.5 ✅
- [X] T008 [P] Implement JWT token extraction logic in API route proxy to work with Better Auth session tokens per plan.md authentication flow ✅
- [X] T009 [P] Implement FastAPI backend fetch in API route proxy to POST to /api/{user_id}/chat with Authorization header per contracts/api-contract.md ✅

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Chat Interface for Task Management (Priority: P1) 🎯 MVP

**Goal**: Enable users to manage tasks through single-turn chat messages with AI agent

**Independent Test**: Send chat messages requesting task operations and verify agent correctly invokes MCP tools and returns accurate task state

### Tests for User Story 1

- [ ] T010 [P] [US1] Create test file frontend/components/chat/__tests__/MessageList.test.tsx with MessageList component render test
- [ ] T011 [P] [US1] Create test file frontend/components/chat/__tests__/MessageBubble.test.tsx with MessageBubble user/assistant variant render test
- [ ] T012 [P] [US1] Create test file frontend/components/chat/__tests__/ChatInput.test.tsx with ChatInput form submission and validation test
- [ ] T013 [P] [US1] Create test file frontend/components/chat/__tests__/ToolCallCard.test.tsx with ToolCallCard display and expand/collapse test

### Implementation for User Story 1

- [X] T014 [US1] Create MessageList component in frontend/components/chat/MessageList.tsx to display messages in scrollable viewport per plan.md component architecture ✅
- [X] T015 [US1] Implement MessageBubble component in frontend/components/chat/MessageBubble.tsx to render user and assistant messages with visual distinction per FR-006 and plan.md ✅
- [X] T016 [US1] Implement ChatInput component in frontend/components/chat/ChatInput.tsx with text input field and send button per FR-004 and plan.md component architecture ✅
- [X] T017 [US1] Add input validation to ChatInput component to prevent empty message submission per FR-022 and plan.md error handling ✅
- [X] T018 [US1] Implement loading state in ChatInput component to disable input and show "Sending..." text while processing per FR-008 and FR-027 ✅
- [X] T019 [US1] Create ToolCallCard component in frontend/components/chat/ToolCallCard.tsx to display tool call information per FR-014 and plan.md ✅
- [X] T020 [US1] Implement expand/collapse functionality in ToolCallCard component to show/hide tool parameters and results per plan.md ✅
- [X] T021 [US1] Create ChatContainer component in frontend/components/chat/ChatContainer.tsx to orchestrate chat UI components per plan.md component architecture ✅
- [X] T022 [US1] Integrate Vercel AI SDK useChat hook in ChatContainer component to manage chat state (messages, input, loading, error) per plan.md Section 1.4 ✅
- [X] T023 [US1] Wire up useChatPersistence hook in ChatContainer component to load and save conversation_id per FR-012 and plan.md ✅
- [X] T024 [US1] Configure useChat hook to call /api/chat/proxy endpoint and pass conversation_id in request body per plan.md Section 1.4 ✅
- [X] T025 [US1] Implement message rendering logic in MessageList component to display messages in chronological order per FR-005 and data-model.md ✅
- [X] T026 [US1] Add onFinish callback to useChat hook in ChatContainer to extract and save conversation_id from API response per FR-011 and research.md ✅
- [X] T027 [US1] Create chat page in frontend/app/chat/page.tsx to render ChatContainer component per plan.md project structure ✅
- [X] T028 [US1] Add basic layout and styling to chat page with header, scrollable message area, and input section per quickstart.md Step 3 ✅
- [X] T029 [US1] Implement auto-focus on message input field on page load per FR-028 using useRef and useEffect ✅
- [X] T030 [US1] Add visual feedback to send button in ChatInput component to show press state per FR-031 using button active states ✅
- [X] T031 [US1] Implement duplicate message prevention in ChatContainer component to prevent rapid double-submit per FR-030 using local isSending state ✅
- [X] T032 [US1] Clear input field after successful message send in ChatContainer component per FR-029 using useChat hook's handleInputChange ✅

**Checkpoint**: At this point, User Story 1 should be fully functional - users can send single-turn chat messages to manage tasks via AI agent

---

## Phase 4: User Story 2 - Conversation Persistence (Priority: P2)

**Goal**: Enable users to have multi-turn conversations where agent maintains context across message exchanges

**Independent Test**: Send sequence of related messages and verify agent remembers and references context from previous messages

### Tests for User Story 2

- [ ] T033 [P] [US2] Create test file frontend/hooks/__tests__/use-chat-persistence.test.tsx with localStorage load/save/clear functionality test
- [ ] T034 [P] [US2] Create test file frontend/app/chat/__tests__/page.test.tsx with conversation persistence across page refresh test

### Implementation for User Story 2

- [ ] T035 [P] [US2] Implement conversation_id loading logic in useChatPersistence hook to read from localStorage on mount per data-model.md and plan.md
- [ ] T036 [US2] Implement conversation_id saving logic in useChatPersistence hook to write to localStorage when updated per data-model.md and FR-012
- [ ] T037 [US2] Add conversation_id clearing logic in useChatPersistence hook to remove from localStorage per data-model.md
- [ ] T038 [US2] Configure useChat hook initialMessages parameter in ChatContainer to load existing messages when conversation_id exists per FR-019 and plan.md
- [ ] T039 [US2] Pass conversation_id from useChatPersistence to useChat hook body parameter in ChatContainer per plan.md Section 1.4

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently - users can have multi-turn conversations with context

---

## Phase 5: User Story 3 - Error Handling and Feedback (Priority: P3)

**Goal**: Provide users with clear feedback on tool operations and helpful error messages when operations fail

**Independent Test**: Trigger various error conditions and verify agent returns user-friendly error messages

### Tests for User Story 3

- [ ] T040 [P] [US3] Create test file frontend/components/chat/__tests__/ErrorMessage.test.tsx with error display and retry button test
- [ ] T041 [P] [US3] Create test file frontend/app/api/chat/proxy/__tests__/route.test.tsx with error response handling test

### Implementation for User Story 3

- [ ] T042 [P] [US3] Create ErrorMessage component in frontend/components/chat/ErrorMessage.tsx to display error messages with optional retry button per plan.md component architecture
- [ ] T043 [US3] Implement error state display in ChatContainer component to show ErrorMessage when error object exists per FR-020 and plan.md
- [ ] T044 [US3] Add error dismiss functionality to ErrorMessage component to clear error when user sends new message per FR-023
- [ ] T045 [US3] Implement retry functionality in ErrorMessage component to call handleSubmit again when user clicks retry per plan.md error handling
- [ ] T046 [US3] Add network error handling in API route proxy to catch fetch failures and return user-friendly message per FR-020 and plan.md Section 1.6
- [ ] T047 [US3] Implement timeout handling in API route proxy to detect request timeouts and return timeout error message per FR-021 and plan.md Section 1.6
- [ ] T048 [US3] Add authentication error handling in API route proxy to detect 401/403 responses and return session expired message per FR-024 and plan.md
- [ ] T049 [US3] Implement rate limit error handling in API route proxy to detect 429 responses and return retry prompt per FR-025 and plan.md Section 1.6
- [ ] T050 [US3] Add server error handling in API route proxy to detect 5xx responses and return service unavailable message per FR-026 and plan.md Section 1.6
- [ ] T051 [US3] Map error types to user-friendly messages in ErrorMessage component using error constants from data-model.md per plan.md Section 1.6

**Checkpoint**: All user stories should now be independently functional - users get transparent tool feedback and helpful error messages

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [X] T052 [P] Add Tailwind CSS styling to MessageList component for proper scrolling and spacing per quickstart.md Step 3.1 ✅
- [X] T053 [P] Add responsive design to chat page to work on mobile and desktop devices per plan.md target platform ✅
- [X] T054 [P] Add accessibility attributes (ARIA labels, keyboard navigation) to ChatInput component per WCAG standards ✅
- [X] T055 [P] Add loading spinner animation to MessageList component during message processing per FR-007 timing requirement ✅
- [X] T056 [P] Add smooth scroll behavior to MessageList component when new messages arrive per plan.md UI constants ✅
- [X] T057 [P] Add message length validation to ChatInput component to enforce 5000 character limit per FR-009 and UI constants ✅
- [X] T058 [P] Add TypeScript strict mode configuration to frontend/tsconfig.json for type safety ✅
- [X] T059 [P] Create README in frontend/src/chat/ documenting chat interface setup, usage, and troubleshooting per plan.md deliverables ✅

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Story 1 (Phase 3)**: Depends on Foundational phase - BLOCKS US2 and US3 (MVP requires chat UI)
- **User Story 2 (Phase 4)**: Depends on Foundational + US1 completion (builds on chat interface)
- **User Story 3 (Phase 5)**: Depends on Foundational + US1 completion (can proceed in parallel with US2)
- **Polish (Phase 6)**: Depends on all user stories being complete

### Parallel Execution Opportunities

**Phase 1 (Setup)**: T002, T003, T004 can run in parallel (different directories)

**Phase 2 (Foundational)**: T005, T006, T007 can run in parallel (different files)

**Phase 3 (US1 Tests)**: T010-T013 can run in parallel (different test files)

**Phase 3 (US1 Implementation)**: T015, T016 can run in parallel after T014; T019, T020 can run in parallel after T014

**Phase 4 (US2 Tests)**: T033, T034 can run in parallel

**Phase 4 (US2 Implementation)**: T035, T036, T037 can run in parallel after foundation

**Phase 5 (US3 Tests)**: T040, T041 can run in parallel

**Phase 5 (US3 Implementation)**: T042, T043 can run in parallel after foundation; T046-T050 can run in parallel (different error types)

**Phase 6 (Polish)**: T052-T059 can run in parallel (different files/concerns)

---

## Independent Test Criteria

### User Story 1 (P1 - MVP)
**Can be fully tested by**: Sending a chat message "Show me my tasks" and verifying:
1. Message is sent to backend with proper authentication
2. Response includes task list from backend
3. Message displays in MessageList in correct order
4. Tool calls (if any) display in ToolCallCard components
5. Loading state appears during processing

### User Story 2 (P2)
**Can be fully tested by**: Sending two messages in sequence "Add task: Buy groceries" then "Show me my tasks" and verifying:
1. First message creates task via backend
2. Second message shows updated task list including new task
3. conversation_id persists between requests
4. Page refresh maintains conversation context

### User Story 3 (P3)
**Can be fully tested by**: Sending messages while backend is down and verifying:
1. Network error displays user-friendly error message
2. ErrorMessage component shows retry option
3. Retry button resubmits the failed request
4. Different error types (401, 429, 500) show appropriate messages

---

## Implementation Strategy

### MVP Scope (Recommended Starting Point)

**MVP = User Story 1 (Phase 3) only**

This provides:
- ✅ Chat interface accepting user messages
- ✅ Vercel AI SDK integration with backend
- ✅ Single-turn task management (create, list, complete, update, delete)
- ✅ Tool call transparency via ToolCallCard components
- ✅ Basic error handling
- ✅ Message persistence via useChat hook

**Value**: Users can manage tasks entirely through chat without UI controls

### Incremental Delivery

**After MVP**, add features in priority order:

1. **Add User Story 2** (conversation persistence) - Enables multi-turn workflows
2. **Add User Story 3** (error handling & feedback) - Improves UX and trust
3. **Add Polish phase** optimizations - Responsive design, accessibility, animations

Each increment is independently testable and delivers user value.

---

## Total Task Count

- **Phase 1 (Setup)**: 4 tasks
- **Phase 2 (Foundational)**: 5 tasks
- **Phase 3 (US1 - MVP)**: 23 tasks (4 tests + 19 implementation)
- **Phase 4 (US2)**: 7 tasks (2 tests + 5 implementation)
- **Phase 5 (US3)**: 12 tasks (2 tests + 10 implementation)
- **Phase 6 (Polish)**: 8 tasks

**Total**: 59 tasks

**Parallel Opportunities**: ~25% of tasks can run in parallel within their phases

**Estimated MVP Effort**: 32 tasks (Setup + Foundational + US1) = core chat functionality

---

**Format Validation**: ✅ All tasks follow the required checklist format (checkbox, ID, labels, file paths)
