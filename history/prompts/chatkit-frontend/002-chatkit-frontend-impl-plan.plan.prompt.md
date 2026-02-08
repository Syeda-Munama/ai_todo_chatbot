---
id: 002
title: ChatKit Frontend Implementation Plan
stage: plan
date: 2026-02-08
surface: agent
model: claude-sonnet-4-5-20250929
feature: chatkit-frontend
branch: 006-chatkit-frontend
user: hackathon-participant
command: /sp.plan
labels: ["planning", "frontend", "vercel-ai-sdk", "nextjs", "architecture"]
links:
  spec: ../specs/006-chatkit-frontend/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/006-chatkit-frontend/plan.md
  - specs/006-chatkit-frontend/research.md
  - specs/006-chatkit-frontend/data-model.md
  - specs/006-chatkit-frontend/contracts/api-contract.md
  - specs/006-chatkit-frontend/quickstart.md
  - CLAUDE.md (updated with Vercel AI SDK)
tests:
  - None (planning phase only)
---

## Prompt

/sp.plan

Spec: ChatKit Frontend

Objective:
Implement a minimal, authenticated chat UI backed by the chat API.

Plan:

1. ChatKit Setup
- Install and configure OpenAI ChatKit
- Initialize chat interface

2. Authentication Integration
- Access user JWT token
- Attach Authorization header to requests
- Prevent unauthenticated access

3. Chat API Integration
- Send messages to POST /api/{user_id}/chat
- Pass conversation_id when available
- Handle response and tool_calls

4. UI State Handling
- Render user and assistant messages
- Handle loading and error states
- Maintain conversation continuity

5. Verification
- Confirm chat works end-to-end
- Verify conversation resumes correctly
- Validate error handling

Success criteria:
- Chat UI fully functional
- Correct API integration
- Clean user experience

## Response snapshot

Created comprehensive implementation plan for ChatKit Frontend with:

**Phase 0: Research & Technology Decisions**
- Resolved ChatKit library question: OpenAI ChatKit exists but requires OpenAI-hosted backend (incompatible with FastAPI)
- Decision: Use Vercel AI SDK instead (designed for Next.js + custom backend)
- Research documented in research.md with 5 major decisions:
  1. Chat UI Library: Vercel AI SDK (rejected OpenAI ChatKit)
  2. UI Implementation: Custom Tailwind CSS components
  3. Authentication: Next.js API route proxy with server-side JWT
  4. State Persistence: Client-side localStorage for conversation_id
  5. Message Rendering: Response text + collapsible tool call cards

**Phase 1: Design & Contracts**
- Created data-model.md with client-side TypeScript interfaces (ChatMessage, ToolCallInfo, ChatState, ChatError, ChatRequest, ChatResponse)
- Created contracts/api-contract.md referencing backend API contract from Feature 005
- Created quickstart.md with step-by-step implementation guide (7 steps)
- Component architecture defined: ChatPage → ChatContainer → (MessageList, ChatInput, ErrorMessage) → (MessageBubble, ToolCallCard)
- State management strategy: Vercel AI SDK useChat hook + custom useChatPersistence hook

**Constitution Check**
- All 7 principles passed (no violations)
- Technology stack compliant: Next.js 16+, TypeScript, Tailwind CSS 4, React hooks
- Security: Server-side JWT validation via Next.js API route proxy
- Stateless: No server-side session storage, localStorage for conversation_id only
- Tool-first: Frontend is UI-only, no agent logic or direct database access

**Architecture Decisions**
- Key decision: Vercel AI SDK over OpenAI ChatKit due to FastAPI backend architecture
- Rationale: ChatKit requires OpenAI-hosted workflows; Vercel AI SDK designed for Next.js + custom backend
- ADR documented in research.md Decision 1

**Project Structure**
- Frontend: Next.js App Router with new /app/chat/page.tsx and /app/api/chat/proxy/route.ts
- Components: /components/chat/ directory with 7 React components
- Integration: Next.js API route proxy for JWT validation + backend calls
- Dependencies: Vercel AI SDK (ai package) to be added

**Next Steps**
- Phase 1 artifacts complete (research, data-model, contracts, quickstart)
- Ready for user approval of plan
- Then proceed to /sp.tasks for task generation

## Outcome

- ✅ Impact: Complete technical plan with all research questions resolved
- 🧪 Tests: No tests (planning phase)
- 📁 Files: 5 design artifacts created (plan.md, research.md, data-model.md, contracts/api-contract.md, quickstart.md)
- 🔁 Next prompts: Ready for /sp.tasks (task generation) or user review/approval
- 🧠 Reflection: Critical discovery that OpenAI ChatKit requires OpenAI-hosted backend, which conflicts with FastAPI architecture. Vercel AI SDK is the correct choice for Next.js + FastAPI integration. All constitutional gates passed. Plan provides clear implementation path with quickstart guide for rapid hackathon development.

## Evaluation notes (flywire)

- Failure modes observed: Initial assumption that OpenAI ChatKit would work was incorrect; research revealed architectural incompatibility
- Graders run and results (PASS/FAIL): Constitution Check - ALL PASS (7/7 principles)
- Prompt variant: None (initial planning prompt)
- Next experiment: None - plan complete and ready for task generation

---

**Key Decision**: Vercel AI SDK selected over OpenAI ChatKit because ChatKit requires OpenAI-hosted Agent Builder workflows, which conflicts with the existing FastAPI backend architecture (Feature 005). Vercel AI SDK provides the useChat hook designed for Next.js + custom backend integration, full control over JWT authentication flow, and no vendor lock-in.
