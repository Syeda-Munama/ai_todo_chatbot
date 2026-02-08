# Implementation Plan: ChatKit Frontend for Todo AI Chatbot

**Branch**: `006-chatkit-frontend` | **Date**: 2026-02-08 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/006-chatkit-frontend/spec.md`

## Summary

Implement a minimal, authenticated chat UI for the Todo AI Chatbot that enables users to manage tasks through natural language conversations. The frontend will integrate with the existing FastAPI backend chat endpoint (`/api/{user_id}/chat`) using Vercel AI SDK for React hook-based state management and custom Tailwind CSS components for the chat interface.

**Primary Requirement**: Enable users to send natural language messages ("Add a task: Buy groceries") and receive AI agent responses with full transparency of tool invocations.

**Technical Approach**:
- **UI Library**: Vercel AI SDK (`ai` package) with `useChat` hook for state management
- **Components**: Custom React components built with Tailwind CSS 4 (no third-party chat UI library)
- **Authentication**: Next.js API route proxy with server-side JWT validation
- **Backend Integration**: Direct fetch calls to FastAPI `/api/{user_id}/chat` endpoint
- **State Persistence**: Client-side localStorage for conversation_id
- **Rendering**: Response text + collapsible tool call cards for transparency

## Technical Context

**Language/Version**: TypeScript 5.x (required for Next.js 16+)
**Primary Dependencies**:
- Vercel AI SDK (`ai` package) - Chat state management
- Next.js 16.1.6 (App Router) - Frontend framework
- React 19.2.3 - UI library
- Tailwind CSS 4 - Styling
- Better Auth (existing) - JWT authentication

**Storage**:
- Client-side localStorage (conversation_id persistence)
- Backend: Neon PostgreSQL (via FastAPI, already implemented)

**Testing**:
- Jest/React Testing Library (standard for Next.js)
- Manual E2E testing with FastAPI backend

**Target Platform**:
- Modern browsers: Chrome, Firefox, Safari, Edge (latest 2 versions)
- Desktop and mobile responsive design

**Project Type**: Web application (Next.js frontend + FastAPI backend)

**Performance Goals**:
- Message send-to-response: < 3 seconds (SC-001)
- Chat interface load: < 2 seconds (SC-006)
- Loading state display: < 100ms (SC-007)
- 95% message success rate (SC-002)

**Constraints**:
- Timeline: Phase 3 hackathon (rapid development)
- Must work with existing FastAPI backend (Feature 005)
- Must integrate with existing Better Auth (Feature 001)
- No custom chat UI components meant "no ChatKit library", not "no UI"
- JWT authentication required on every request
- No agent logic in frontend (UI only, per constitution)

**Scale/Scope**:
- Single-page chat interface
- Supports up to 100 messages per conversation (backend limit)
- 5 core task management actions via chat (add, list, complete, update, delete)

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### I. Spec-Driven Agentic Development

✅ **PASSES** - All frontend implementation will trace to specific functional requirements:
- FR-001 to FR-031 define all required functionality
- User stories (US1 P1, US2 P2, US3 P3) prioritize implementation
- Each component will reference spec requirement in comments

### II. Strong User Isolation & Security

✅ **PASSES** - JWT authentication enforced:
- Next.js API route proxy validates JWT on server-side (secure)
- JWT never exposed to client-side JavaScript
- User ID extracted from JWT and validated against path parameter
- Better Auth integration (existing from Feature 001)

**Implementation**: Server-side JWT validation in `/api/chat/proxy` route

### III. Tool-First AI Interaction

✅ **PASSES** - Frontend is UI-only (per constitution):
- No agent logic in frontend
- No direct database access
- All AI agent behavior happens on backend (Feature 005)
- Frontend only displays responses and tool call information

**Implementation**: Chat UI renders tool_calls from backend response (FR-014)

### IV. Stateless Server Design

✅ **PASSES** - Frontend is stateless by design:
- No server-side session storage in Next.js
- Conversation state persisted via localStorage (client-side only)
- Each request independently authenticated via JWT
- Backend handles statelessness (Feature 005)

**Implementation**: conversation_id stored in localStorage, sent with each request

### V. Deterministic Execution

✅ **PASSES** - Predictable UI behavior:
- Chat UI renders messages in chronological order
- No randomness in user interactions
- Error handling follows defined patterns (FR-020 to FR-026)
- Tool call display is deterministic based on backend response

**Implementation**: Message rendering based on backend response data

### VI. Zero Manual Coding

✅ **PASSES** - All code generated via agents:
- Will use `/sp.implement` with specialized agents
- Frontend components built via nextjs-app-router-reviewer agent
- No manual edits outside agent execution

### VII. Agent Decision Traceability

✅ **PASSES** - Tool call transparency:
- All tool_calls from backend response displayed to user (FR-014)
- Tool call information shown in expandable cards
- Users can see what agent did (transparency)

**Implementation**: ToolCallCard component renders tool_name, parameters, result

### Technology Stack Compliance

✅ **PASSES** - Using approved stack:
- Frontend: Next.js 16+ ✅
- Language: TypeScript ✅
- Styling: Tailwind CSS 4 ✅
- State Management: React hooks ✅
- AI Integration: Client-side chat UI only (no agent logic) ✅

**Note**: Using Vercel AI SDK instead of OpenAI ChatKit due to architectural constraints (see research.md Decision 1). This is a library selection, not a stack violation.

### Architecture Decision Records

**Decision Required**: OpenAI ChatKit vs. Vercel AI SDK

**Rationale for Vercel AI SDK**:
1. ChatKit requires OpenAI-hosted backend (conflicts with FastAPI)
2. Vercel AI SDK designed for Next.js + custom backend architecture
3. Full control over JWT authentication flow
4. No vendor lock-in
5. Better alignment with constitution (stateless, tool-first)

**ADR Status**: Documented in research.md (Decision 1)

## Project Structure

### Documentation (this feature)

```text
specs/006-chatkit-frontend/
├── plan.md              # This file (/sp.plan command output)
├── research.md          # Phase 0 output - Technology decisions
├── data-model.md        # Phase 1 output - Client-side data structures
├── quickstart.md        # Phase 1 output - Setup guide
├── contracts/           # Phase 1 output - API contract (reference to backend)
└── tasks.md             # Phase 2 output (/sp.tasks command - NOT created yet)
```

### Source Code (repository root)

```text
frontend/                              # Next.js 16+ App Router application
├── app/                               # App Router directory
│   ├── api/                           # API routes (authentication proxy)
│   │   └── chat/
│   │       └── proxy/
│   │           └── route.ts           # Next.js API route for JWT + backend proxy
│   ├── chat/                          # Chat page (new)
│   │   ├── page.tsx                   # Main chat interface page
│   │   └── layout.tsx                 # Chat page layout (optional)
│   ├── globals.css                    # Global styles (existing)
│   ├── layout.tsx                     # Root layout (existing)
│   └── page.tsx                       # Homepage (existing)
├── components/
│   └── chat/                          # Chat components (new directory)
│       ├── ChatContainer.tsx          # Main chat layout wrapper
│       ├── MessageList.tsx            # Scrollable message display
│       ├── MessageBubble.tsx          # Individual message (user/assistant)
│       ├── ChatInput.tsx              # Text input with send button
│       ├── LoadingIndicator.tsx       # Spinner during processing
│       ├── ErrorMessage.tsx           # Error display with retry
│       └── ToolCallCard.tsx           # Tool call information display
├── lib/
│   └── chat.ts                        # Chat utilities and helpers (new)
├── hooks/
│   └── use-chat-persistence.ts        # Custom hook for localStorage (new)
└── package.json                       # Dependencies (update with Vercel AI SDK)

backend/                                # FastAPI backend (existing, Feature 005)
├── src/
│   ├── api/
│   │   └── chat.py                    # POST /api/{user_id}/chat (already implemented)
│   └── ...                            # Other backend code
```

**Structure Decision**: Selected Option 2 (Web application) as this is a frontend feature building on existing backend. The frontend follows Next.js 16+ App Router conventions with a `app/` directory structure. Chat components are organized in a dedicated `components/chat/` directory for clarity.

## Complexity Tracking

> No constitutional violations requiring justification. All gates passed.

## Phase 0: Research & Technology Decisions

**Status**: ✅ COMPLETE - See [research.md](./research.md)

### Decisions Made

1. **Chat UI Library**: Vercel AI SDK (rejected OpenAI ChatKit due to backend architecture mismatch)
2. **UI Implementation**: Custom Tailwind CSS components (no third-party chat UI library)
3. **Authentication**: Next.js API route proxy with server-side JWT validation
4. **State Persistence**: Client-side localStorage for conversation_id
5. **Message Rendering**: Response text + collapsible tool call cards

### Key Findings

- OpenAI ChatKit exists but requires OpenAI-hosted workflows (incompatible with FastAPI backend)
- Vercel AI SDK provides `useChat` hook designed for Next.js + custom backend
- Custom UI components are straightforward with Tailwind CSS
- JWT authentication best handled via Next.js API route proxy (security)

## Phase 1: Design & Contracts

**Status**: 🔄 IN PROGRESS

### 1.1 Client-Side Data Model

See [data-model.md](./data-model.md) (to be created)

**Key Entities**:
- `ChatMessage`: User and assistant messages
- `ToolCall`: Agent tool invocation information
- `ChatState`: Conversation state and metadata
- `ChatError`: Error types and recovery actions

### 1.2 API Contract

**Reference**: Backend contract defined in [specs/005-ai-agent-chat/contracts/chat-api.yaml](../005-ai-agent-chat/contracts/chat-api.yaml)

**Frontend Integration Contract**:

#### Request Format (Frontend → Next.js API Route)

```typescript
interface ChatRequest {
  message: string;
  conversation_id?: string | null;
}
```

#### Response Format (FastAPI → Frontend)

```typescript
interface ChatResponse {
  response: string;
  conversation_id: string;
  tool_calls: ToolCallInfo[];
}

interface ToolCallInfo {
  tool_call_id: string;
  tool_name: string;
  parameters: Record<string, unknown>;
  result: unknown;
}
```

#### Error Response Format

```typescript
interface ChatError {
  detail: string;
  error?: string;
}
```

### 1.3 Component Architecture

```
ChatPage (app/chat/page.tsx)
  │
  ├─► ChatContainer (components/chat/ChatContainer.tsx)
  │     │
  │     ├─► MessageList (components/chat/MessageList.tsx)
  │     │     ├─► MessageBubble (user) [FR-006]
  │     │     ├─► MessageBubble (assistant) [FR-006]
  │     │     └─► ToolCallCard (if tool_calls present) [FR-014]
  │     │
  │     ├─► ChatInput (components/chat/ChatInput.tsx) [FR-004]
  │     │     ├─► Text input field
  │     │     ├─► Send button [FR-031]
  │     │     └─► Loading indicator (when processing) [FR-007]
  │     │
  │     └─► ErrorMessage (components/chat/ErrorMessage.tsx) [FR-020]
  │           ├─► Error message display
  │           └─► Retry button (for recoverable errors)
```

### 1.4 State Management Strategy

**Using Vercel AI SDK `useChat` Hook**:

```typescript
const {
  messages,           // Message[] - chat history
  input,              // string - current input
  handleInputChange,  // (e) => void - input change handler
  handleSubmit,       // (e) => void - submit handler
  isLoading,          // boolean - loading state
  error,              // Error - error object
  setMessages,        // (messages) => void - update messages
} = useChat({
  api: '/api/chat/proxy',  // Next.js API route
  initialMessages: loadMessagesFromHistory(),  // FR-019
  body: {
    conversation_id: loadConversationId(),  // FR-011
  },
});
```

**Custom State**:
- `conversationId`: Stored in localStorage (FR-012)
- `isSending`: Local state for duplicate prevention (FR-030)

### 1.5 Authentication Flow

```
User sends message
  │
  ├─► ChatInput component calls handleSubmit()
  │
  ├─► useChat hook POSTs to /api/chat/proxy
  │     │
  │     ├─► Next.js API route (route.ts)
  │     │     │
  │     │     ├─► Extract JWT from request (cookie/header)
  │     │     │
  │     │     ├─► Validate JWT with Better Auth
  │     │     │
  │     │     ├─► Extract user_id from JWT
  │     │     │
  │     │     └─► POST to FastAPI backend
  │     │           │
  │     │           ├─► URL: http://localhost:8000/api/{user_id}/chat
  │     │           │
  │     │           ├─► Headers:
  │     │           │   - Authorization: Bearer {jwt_token}
  │     │           │   - Content-Type: application/json
  │     │           │
  │     │           └─► Body:
  │     │                 - message: string
  │     │                 - conversation_id: string | null
  │     │
  │     └─► Return response to useChat hook
  │
  └─► ChatContainer renders new message + tool_calls
```

### 1.6 Error Handling Strategy

**Error Types and Responses** (per FR-020 to FR-026):

| Error Type | HTTP Status | User Message | Action |
|------------|-------------|--------------|--------|
| Network failure | N/A | "Unable to connect. Please check your internet connection and try again." | Retry button |
| Empty message | N/A (client validation) | "Message cannot be empty" | Prevent send |
| Auth failed (401/403) | 401, 403 | "Your session expired. Please log in again." | Redirect to login |
| Rate limit (429) | 429 | "Too many requests. Please wait a moment and try again." | Retry after delay |
| Server error (5xx) | 500, 503 | "Service temporarily unavailable. Please try again later." | Retry button |
| Timeout | N/A | "Request timed out. Please try again." | Retry button |

### 1.7 Quick Start Guide

See [quickstart.md](./quickstart.md) (to be created)

**Overview**:
1. Install Vercel AI SDK: `npm install ai`
2. Create chat page: `app/chat/page.tsx`
3. Build chat components: `components/chat/*`
4. Create API proxy: `app/api/chat/proxy/route.ts`
5. Test with FastAPI backend

## Dependencies & Integration Points

### Required Features (Must Be Complete)

- **Feature 001 (User Authentication)**: ✅ COMPLETE
  - Better Auth configured
  - JWT tokens available
  - User authentication flow working

- **Feature 005 (AI Agent & Chat Orchestration)**: ✅ COMPLETE
  - POST /api/{user_id}/chat endpoint implemented
  - JWT authentication working
  - Tool call transparency implemented
  - Error handling in place

### External Dependencies

- **Vercel AI SDK**: `ai` package from npm
- **FastAPI Backend**: Running on `http://localhost:8000` (development)
- **Better Auth**: Existing authentication setup

### Integration Points

1. **JWT Token Access**: Need to access JWT from Next.js server-side (cookie or header)
2. **User ID Extraction**: Extract user_id from JWT payload for API call
3. **Backend URL**: Configure FastAPI backend URL (environment variable)
4. **CORS**: Backend already configured for frontend domain

## Testing Strategy

### Unit Tests

- **Component Tests**:
  - MessageBubble renders user/assistant variants
  - ChatInput handles Enter key and validation
  - ToolCallCard displays tool information
  - ErrorMessage shows error and retry button

- **Hook Tests**:
  - useChatPersistence loads/saves conversation_id
  - Error handling for localStorage failures

### Integration Tests

- **API Route Test**:
  - JWT validation works
  - Backend proxy returns correct response
  - Error handling for backend failures

- **E2E Flow Test**:
  - Send message → Receive response → Display message + tool_calls
  - Refresh page → Conversation persists
  - Error states → User-friendly messages

### Manual Testing Checklist

- [ ] User can send message "Show me my tasks"
- [ ] Assistant response displays with task list
- [ ] Tool call cards show agent actions
- [ ] Conversation persists after page refresh
- [ ] Error messages display correctly
- [ ] Loading states appear during processing
- [ ] Input disabled while processing
- [ ] Empty message validation works

## Risk Assessment

| Risk | Impact | Probability | Mitigation |
|------|--------|-------------|------------|
| Vercel AI SDK learning curve | Medium | Low | Use official examples and documentation |
| JWT integration complexity | High | Low | Leverage existing Better Auth setup |
| Backend integration issues | High | Medium | Test backend endpoint independently |
| UI development time | Medium | Medium | Start with minimal viable UI |
| Hackathon timeline pressure | High | Medium | Focus on P1 (MVP) only |

## Success Criteria Alignment

| Spec Criterion | Implementation Strategy |
|----------------|------------------------|
| SC-001: <3s response time | Backend already meets this; frontend adds minimal overhead |
| SC-002: 95% success rate | Comprehensive error handling + retry logic |
| SC-003: Conversation persistence | localStorage for conversation_id |
| SC-004: Clear error feedback | Error types mapped to user-friendly messages |
| SC-005: 5 actions via chat | Backend supports all 5 tools (add, list, complete, update, delete) |
| SC-006: <2s interface load | Next.js static generation + minimal dependencies |
| SC-007: <100ms loading state | Immediate loading state on handleSubmit |
| SC-008: Zero data loss | Message ordering from backend, chronological rendering |

## Next Steps

1. **Complete Phase 1 Design**:
   - Create `data-model.md` with client-side data structures
   - Create `contracts/` directory with API contract reference
   - Create `quickstart.md` with setup instructions

2. **Wait for User Approval** of plan before proceeding to `/sp.tasks`

3. **Phase 2: Task Generation** (`/sp.tasks`):
   - Generate actionable tasks organized by user story
   - Define acceptance criteria per task
   - Establish task dependencies

---

**Plan Status**: ✅ COMPLETE - Ready for user review and Phase 1 artifact generation
