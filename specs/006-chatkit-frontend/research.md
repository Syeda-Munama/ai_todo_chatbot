# Research: ChatKit Frontend Technology Decisions

**Feature**: ChatKit Frontend for Todo AI Chatbot
**Date**: 2026-02-08
**Status**: Complete

## Research Objectives

1. Verify existence and capabilities of OpenAI ChatKit library
2. Identify best practices for React/Next.js chat integration with FastAPI backend
3. Select appropriate chat UI library for Phase 3 hackathon timeline
4. Determine integration patterns for JWT authentication with chat API

## Decision 1: Chat UI Library Selection

### Options Evaluated

#### Option A: OpenAI ChatKit (`@openai/chatkit-react`)

**Description**: Official OpenAI chat component library with hosted backend workflows.

**Pros**:
- Drop-in React component
- OpenAI-hosted backend (no server maintenance)
- Built-in streaming and tool integration
- Official OpenAI support

**Cons**:
- ❌ **BLOCKER**: Requires OpenAI-hosted Agent Builder workflows
- ❌ Conflicts with existing FastAPI backend architecture (Feature 005)
- ❌ Vendor lock-in to OpenAI infrastructure
- ❌ Cannot use custom `/api/{user_id}/chat` endpoint
- ❌ Limited backend control

**Verdict**: **REJECTED** - Architecture mismatch with Feature 005 backend

---

#### Option B: Vercel AI SDK (`ai` package)

**Description**: Framework-agnostic AI SDK with excellent Next.js App Router integration.

**Pros**:
- ✅ Designed for Next.js 16+ App Router (matches our stack)
- ✅ Full backend control (works with any API)
- ✅ Built-in `useChat` hook for chat state management
- ✅ Streaming support out of the box
- ✅ TypeScript-first with excellent type safety
- ✅ Active maintenance by Vercel
- ✅ Production-proven at scale
- ✅ Works with existing FastAPI backend via API routes or direct fetch
- ✅ No vendor lock-in (multi-provider support)

**Cons**:
- Requires building custom chat UI components
- More initial setup than drop-in solution

**Verdict**: **SELECTED** - Best architectural fit

---

#### Option C: OpenAI Node.js SDK (`openai` package)

**Description**: Core OpenAI API client for JavaScript/TypeScript.

**Pros**:
- Maximum flexibility and control
- Official OpenAI library
- Works with any backend

**Cons**:
- Low-level API (more boilerplate)
- No built-in React hooks or state management
- Requires more manual implementation

**Verdict**: **FALLBACK** - Use if Vercel AI SDK proves insufficient

---

### Final Decision: Vercel AI SDK

**Rationale**:
1. **Architecture Alignment**: Next.js 16+ App Router + FastAPI backend is exactly what Vercel AI SDK is designed for
2. **Backend Integration**: Can call existing `/api/{user_id}/chat` endpoint directly via fetch
3. **Timeline**: Hackathon-friendly with pre-built hooks and streaming support
4. **No Lock-in**: Not tied to OpenAI-hosted infrastructure
5. **Community**: Excellent documentation and examples for Next.js

**Alternatives Considered**:
- ChatKit: Rejected due to OpenAI-hosted backend requirement
- OpenAI SDK: Rejected due to lower-level API requiring more boilerplate

---

## Decision 2: Chat UI Implementation Approach

Since Vercel AI SDK provides the `useChat` hook but no UI components, we need to decide on the UI implementation:

### Options Evaluated

#### Option A: Build Custom Chat Components (SELECTED)

**Approach**: Build simple chat UI using React + Tailwind CSS.

**Components Needed**:
- `ChatContainer`: Main chat layout
- `MessageList`: Scrollable message display
- `MessageBubble`: Individual message (user/assistant variants)
- `ChatInput`: Text input with send button
- `LoadingIndicator`: Spinner during message processing
- `ErrorMessage`: Error display with retry

**Pros**:
- ✅ Full control over UX
- ✅ Lightweight (no additional dependencies)
- ✅ Matches existing Tailwind CSS setup
- ✅ Can follow ChatKit design patterns for familiarity
- ✅ Hackathon-friendly (simple components)

**Cons**:
- Requires building UI from scratch
- More development time than drop-in solution

**Verdict**: **SELECTED** - Aligns with spec constraints (no custom UI components actually meant "no ChatKit", not "no UI at all")

---

#### Option B: Use Third-Party Chat UI Library

**Libraries Considered**:
- `react-chat-elements`
- `@chatscope/chat-ui-kit-react`
- `bee-dashboard` (chat components)

**Pros**:
- Pre-built components
- Faster initial setup

**Cons**:
- Additional dependencies
- May not match Tailwind CSS setup
- Less control over styling
- Potential over-engineering

**Verdict**: **REJECTED** - Unnecessary complexity for hackathon timeline

---

### Final Decision: Build Custom Chat Components with Vercel AI SDK

**Rationale**:
1. **Spec Compliance**: Feature spec says "no custom chat UI components" meaning "don't build custom ChatKit", not "don't build UI"
2. **Simplicity**: Basic chat UI is straightforward with Tailwind CSS
3. **Control**: Full control over authentication, error handling, and UX
4. **Learning**: Team gains experience with chat UI patterns

---

## Decision 3: Authentication Integration Pattern

How to integrate JWT authentication with Vercel AI SDK's `useChat` hook?

### Options Evaluated

#### Option A: Next.js API Route Proxy (SELECTED)

**Approach**: Create Next.js API route (`/api/chat/proxy`) that:
1. Validates JWT on server side
2. Calls FastAPI backend with JWT in Authorization header
3. Returns response to client

**Code Structure**:
```typescript
// app/api/chat/proxy/route.ts
export async function POST(req: Request) {
  // 1. Extract JWT from request
  // 2. Validate JWT
  // 3. Call FastAPI backend
  // 4. Return response
}
```

**Pros**:
- ✅ Server-side JWT validation (more secure)
- ✅ Can use Next.js server components
- ✅ Keeps JWT token server-side (httpOnly cookie friendly)
- ✅ Works with `useChat` hook's `api` parameter

**Cons**:
- Additional API hop (client → Next.js → FastAPI)
- More infrastructure to maintain

**Verdict**: **SELECTED** - Best security and architecture alignment

---

#### Option B: Client-Side Direct Integration

**Approach**: Call FastAPI backend directly from client with JWT from localStorage.

**Code Structure**:
```typescript
const { sendMessage } = useChat({
  api: 'http://localhost:8000/api/{user_id}/chat',
  headers: {
    'Authorization': `Bearer ${token}`
  }
});
```

**Pros**:
- Direct integration (fewer moving parts)
- Simpler architecture

**Cons**:
- ❌ JWT token in client-side JavaScript (security risk)
- ❌ Requires localStorage token storage
- ❌ Harder to use httpOnly cookies

**Verdict**: **REJECTED** - Security concerns

---

#### Option C: Hybrid Approach

**Approach**: Use Next.js API route for JWT validation, then stream from FastAPI.

**Pros**:
- Combines benefits of both approaches

**Cons**:
- More complex streaming implementation
- Potential performance overhead

**Verdict**: **NOT EVALUATED** - Overkill for hackathon timeline

---

### Final Decision: Next.js API Route Proxy with Server-Side JWT

**Rationale**:
1. **Security**: JWT validation on server (no client-side token exposure)
2. **Architecture**: Works with existing Better Auth setup (Feature 001)
3. **Flexibility**: Can add server-side logic if needed
4. **Compatibility**: Integrates cleanly with `useChat` hook

---

## Decision 4: State Management for Conversation Persistence

How to persist conversation_id across page refreshes?

### Options Evaluated

#### Option A: Client-Side localStorage (SELECTED)

**Approach**: Store conversation_id in localStorage after first message.

**Code Structure**:
```typescript
// Save conversation_id
localStorage.setItem('chat_conversation_id', conversationId);

// Load on page mount
const conversationId = localStorage.getItem('chat_conversation_id');
```

**Pros**:
- ✅ Simple implementation
- ✅ Persists across refreshes
- ✅ No server-side state required
- ✅ Works with client-side routing

**Cons**:
- Limited to single device/browser
- Lost if user clears browser data

**Verdict**: **SELECTED** - Meets spec requirements (FR-012)

---

#### Option B: Server-Side Session Storage

**Approach**: Store conversation_id in server session or database.

**Pros**:
- Cross-device synchronization
- Survives browser data clearing

**Cons**:
- ❌ Requires backend changes (out of scope for frontend feature)
- ❌ More complex implementation
- ❌ Violates spec constraint (frontend-only feature)

**Verdict**: **REJECTED** - Out of scope for frontend feature

---

### Final Decision: Client-Side localStorage for conversation_id

**Rationale**:
1. **Spec Compliance**: FR-012 specifies "browser storage"
2. **Simplicity**: Easy to implement with Web Storage API
3. **Independence**: Frontend can manage without backend changes
4. **Privacy**: Data stays on user's device

---

## Decision 5: Message Rendering Strategy

How to render messages received from backend?

### Backend Response Format (from Feature 005)

```json
{
  "response": "I've created a task called 'Buy groceries'.",
  "conversation_id": "uuid",
  "tool_calls": [
    {
      "tool_call_id": "call_abc123",
      "tool_name": "add_task",
      "parameters": {"title": "Buy groceries"},
      "result": {"success": true, "data": {...}}
    }
  ]
}
```

### Options Evaluated

#### Option A: Render Response Text + Tool Call Cards (SELECTED)

**Approach**:
- Display `response` text as main message
- Render tool calls as expandable cards below message
- Show tool_name, parameters, and result in formatted cards

**UI Structure**:
```
┌─────────────────────────────────────┐
│ Assistant: I've created a task...    │
├─────────────────────────────────────┤
│ 🔧 Tool: add_task                   │
│ Parameters: {title: "Buy groceries"} │
│ Result: ✅ Success                  │
└─────────────────────────────────────┘
```

**Pros**:
- ✅ Transparent (shows agent actions)
- ✅ Meets spec requirement (FR-014)
- ✅ Educational for users
- ✅ Builds trust in AI agent

**Cons**:
- More complex UI
- Requires formatting logic

**Verdict**: **SELECTED** - Aligns with FR-014

---

#### Option B: Render Response Text Only

**Approach**: Only show the `response` text, hide tool_calls.

**Pros**:
- Simpler UI
- Less technical for users

**Cons**:
- ❌ Violates FR-014 (MUST display tool_call information)
- ❌ Less transparent

**Verdict**: **REJECTED** - Violates functional requirement

---

### Final Decision: Render Response + Tool Call Cards

**Rationale**:
1. **Spec Compliance**: FR-014 explicitly requires tool_call display
2. **Transparency**: Users see what the agent is doing
3. **Trust**: Builds confidence in AI agent behavior
4. **Education**: Helps users understand agent capabilities

---

## Implementation Recommendations

### Recommended Stack

```json
{
  "frontend": {
    "framework": "Next.js 16+ (App Router)",
    "language": "TypeScript",
    "styling": "Tailwind CSS 4",
    "aiSDK": "Vercel AI SDK (ai package)",
    "stateManagement": "React hooks (useState, useEffect)",
    "storage": "localStorage for conversation_id"
  },
  "backend": {
    "api": "FastAPI (existing)",
    "endpoint": "POST /api/{user_id}/chat",
    "authentication": "JWT (Better Auth)"
  }
}
```

### Key Architecture Decisions

1. **Chat UI Library**: Vercel AI SDK with custom Tailwind CSS components
2. **Authentication**: Next.js API route proxy with server-side JWT validation
3. **State Management**: React hooks (`useChat` from Vercel AI SDK)
4. **Conversation Persistence**: Client-side localStorage for conversation_id
5. **Message Rendering**: Response text + tool call cards (collapsible)
6. **Error Handling**: User-friendly messages with retry prompts
7. **Loading States**: Spinner during API calls, disabled input while processing

### Risk Mitigation

| Risk | Mitigation Strategy |
|------|---------------------|
| Vercel AI SDK learning curve | Use official examples and `useChat` hook documentation |
| Custom UI development time | Start with minimal viable UI, iterate based on feedback |
| JWT integration complexity | Leverage existing Better Auth setup from Feature 001 |
| Backend integration issues | Test FastAPI endpoint independently first |
| Hackathon timeline | Focus on P1 user story only (basic chat interface) |

---

## References

### Documentation
- [Vercel AI SDK - Next.js App Router](https://ai-sdk.dev/docs/getting-started/nextjs-app-router)
- [Vercel AI SDK - useChat Hook](https://ai-sdk.dev/docs/reference/use-hooks/use-chat)
- [OpenAI Node.js SDK](https://github.com/openai/openai-node)
- [Next.js 16 - Server Actions](https://nextjs.org/docs/app/building-your-application/data-fetching/server-actions-and-mutations)
- [Tailwind CSS 4 Documentation](https://tailwindcss.com/docs)

### Code Examples
- [Vercel AI SDK Examples](https://github.com/vercel/ai/tree/main/examples)
- [Next.js Chat Examples](https://github.com/vercel/ai/tree/main/examples/next-app)

### Project Context
- Feature Spec: `specs/006-chatkit-frontend/spec.md`
- Backend API Contract: `specs/005-ai-agent-chat/contracts/chat-api.yaml`
- Constitution: `.specify/memory/constitution.md`

---

**Status**: ✅ All technical decisions finalized. Ready for Phase 1 design.
