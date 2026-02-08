# Implementation Plan: AI Agent & Chat Orchestration

**Branch**: `005-ai-agent-chat` | **Date**: 2025-02-08 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/005-ai-agent-chat/spec.md`

## Summary

Implement a stateless chat endpoint for Todo AI Chatbot that enables users to manage tasks through natural language conversation. The system uses OpenAI Agents SDK to process user messages, maintain conversation context, and invoke MCP tools for task operations (create, list, complete, update, delete). All conversation state is persisted in PostgreSQL, and the AI agent exclusively uses MCP tools for task mutations per Constitution Principle III (Tool-First AI Interaction).

## Technical Context

**Language/Version**: Python 3.12+
**Primary Dependencies**:
- FastAPI 0.128.4 (web framework)
- OpenAI Agents SDK (AI orchestration) - NEEDS CLARIFICATION: exact package name/version
- SQLModel 0.0.22 (ORM)
- MCP SDK 1.26.0 (tool integration)
- python-jose 3.3.0 (JWT authentication)
- Pydantic 2.12.5 (data validation)

**Storage**: PostgreSQL (Neon Serverless)
- Conversations table
- Messages table
- ToolCalls table
- Existing: User, Task, ToolInvocationLog tables

**Testing**: pytest 8.3.3, pytest-asyncio 0.23.8, httpx 0.27.2
**Target Platform**: Linux server (containerized)
**Project Type**: web (backend API only, no frontend)
**Performance Goals**:
- 95% of chat requests respond within 10 seconds
- Support 100 concurrent chat users
- Conversation history retrieval < 500ms

**Constraints**:
- Stateless request handling (no in-memory session state)
- All task operations must use MCP tools (no direct database access)
- JWT authentication required on all endpoints
- Conversation context window limited by OpenAI model (typically 128k tokens)

**Scale/Scope**:
- Initial deployment: 100 concurrent users
- Conversation history: up to 50 messages per conversation
- Single-turn and multi-turn conversations supported
- No streaming responses (non-streaming request/response)

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### I. Spec-Driven Agentic Development ✅ PASS

- ✅ Feature has approved specification (spec.md)
- ✅ All agent actions derive from functional requirements (FR-001 through FR-024)
- ✅ User stories are prioritized (P1, P2, P3)
- ✅ Agent capabilities explicitly defined in spec
- **Requirements traceability**: Every implementation must reference specific FR or US number

### II. Strong User Isolation & Security ✅ PASS

- ✅ JWT authentication required (FR-002)
- ✅ User_id extracted from JWT and matched to path parameter (FR-003)
- ✅ Database-level user isolation through user_id foreign keys
- ✅ AI agents only access MCP tools (no direct database access)
- ✅ All task mutations through MCP tools only (FR-013)
- **Security requirement**: Invoke security-code-reviewer agent after implementing chat endpoint and JWT validation

### III. Tool-First AI Interaction ✅ PASS

- ✅ AI agent exclusively uses MCP tools for task operations (FR-012, FR-013)
- ✅ MCP tools are the only interface for task mutations
- ✅ Agent configured with access to 5 MCP tools: add_task, list_tasks, complete_task, update_task, delete_task
- ✅ Tool calls recorded in message history (FR-015)
- **Architecture requirement**: Chat endpoint must not bypass MCP tools or access database directly

### IV. Stateless Server Design ✅ PASS

- ✅ Each chat request is independent (FR-005)
- ✅ No in-memory session state
- ✅ All conversation state persisted in database (FR-006, FR-007, FR-008)
- ✅ Stateless request processing confirmed in user plan
- **Implementation requirement**: New database session per request, dispose after response

### V. Deterministic Execution ✅ PASS

- ✅ Agent behavior determined by spec requirements
- ✅ Same inputs (message + conversation history) produce deterministic tool selection
- ✅ All tool calls logged (FR-015, ToolInvocationLog)
- **Predictability**: Agent tool selection is deterministic given conversation context and user message

### VI. Strong User Isolation & Security (Privacy) ✅ PASS

- ✅ Each conversation belongs to single user (FR-010)
- ✅ No cross-user data access
- ✅ User messages sanitized before agent processing (FR-023)
- **Privacy requirement**: Prompt injection protection implemented

### VII. Agent Decision Traceability ✅ PASS

- ✅ All tool calls recorded (FR-015)
- ✅ Tool calls stored in ToolCalls table with parameters and results
- ✅ Complete audit trail from user message to tool execution
- **Observability**: Every agent action traceable through database records

**GATE RESULT**: ✅ **ALL CHECKS PASSED** - Proceed to Phase 0 Research

---

## Project Structure

### Documentation (this feature)

```text
specs/005-ai-agent-chat/
├── plan.md              # This file (/sp.plan command output)
├── research.md          # Phase 0 output (/sp.plan command)
├── data-model.md        # Phase 1 output (/sp.plan command)
├── quickstart.md        # Phase 1 output (/sp.plan command)
├── contracts/           # Phase 1 output (/sp.plan command)
│   └── chat-api.yaml    # OpenAPI specification for chat endpoint
└── tasks.md             # Phase 2 output (/sp.tasks command - NOT created by /sp.plan)
```

### Source Code (repository root)

```text
backend/src/
├── models/
│   ├── conversation.py          # NEW: Conversation entity
│   ├── message.py               # NEW: Message entity
│   ├── tool_call.py             # NEW: ToolCall entity
│   ├── user.py                  # EXISTING
│   ├── task.py                  # EXISTING
│   └── tool_invocation_log.py   # EXISTING
├── api/
│   ├── __init__.py
│   ├── auth.py                  # EXISTING: JWT authentication
│   ├── chat.py                  # NEW: POST /api/{user_id}/chat endpoint
│   └── routes.py                # EXISTING: other API routes
├── agents/
│   ├── __init__.py              # NEW: agents package
│   ├── task_agent.py            # NEW: OpenAI agent configuration
│   └── tools/
│       └── mcp_adapter.py       # NEW: MCP tool adapter for OpenAI agent
├── services/
│   ├── conversation_service.py  # NEW: conversation management logic
│   └── message_service.py       # NEW: message history management
├── schemas/
│   ├── chat.py                  # NEW: request/response schemas for chat API
│   └── __init__.py
├── database/
│   ├── session.py               # EXISTING
│   └── engine.py                # EXISTING
├── config/
│   └── settings.py              # EXISTING: extend with OpenAI API key
└── main.py                      # EXISTING: FastAPI app (add chat router)

tests/
├── api/
│   ├── test_chat.py             # NEW: chat endpoint tests
│   └── test_auth.py             # EXISTING
├── agents/
│   ├── test_task_agent.py       # NEW: agent behavior tests
│   └── test_mcp_adapter.py      # NEW: MCP tool adapter tests
└── services/
    ├── test_conversation_service.py  # NEW: conversation logic tests
    └── test_message_service.py       # NEW: message history tests

migrations/
└── create_conversation_tables.py    # NEW: migration script
```

**Structure Decision**: Web application structure (backend API only, no frontend). Extends existing backend structure with new models, API endpoints, and agent orchestration layer. Follows established patterns from previous features (auth, MCP tools).

## Complexity Tracking

> **No constitutional violations - this section left empty intentionally**

The implementation plan fully complies with all constitutional principles. No complexity tracking required.

---

## Implementation Guidance

### Phase 0: Research ✅ COMPLETE

**Research Output**: `research.md`

**Key Decisions Made**:
1. **OpenAI Assistants API** (openai>=1.50.0) chosen as the AI framework
   - Rationale: Official, maintained, built-in thread management
2. **Hybrid conversation storage**: OpenAI threads + local PostgreSQL database
   - Rationale: Stateless server + full audit trail
3. **MCP Tool Registry pattern** for integrating existing MCP tools
   - Rationale: Clean separation, easy to extend
4. **JWT user_id injection** for security
   - Rationale: Prevents cross-user data access

**All clarifications resolved**: ✅ No open questions

---

### Phase 1: Design ✅ COMPLETE

**Design Artifacts**:

1. **Data Model** (`data-model.md`)
   - Conversation entity (chat sessions)
   - Message entity (conversation history)
   - ToolCall entity (audit trail)
   - Integration with existing User, Task entities

2. **API Contract** (`contracts/chat-api.yaml`)
   - POST /api/{user_id}/chat endpoint
   - Request/response schemas
   - Error responses
   - OpenAPI 3.0 specification

3. **Quickstart Guide** (`quickstart.md`)
   - Installation instructions
   - Configuration steps
   - Testing examples
   - Troubleshooting guide

**Design Status**: ✅ Ready for implementation

---

### Phase 2: Implementation (Next Step)

**NOT PART OF /sp.plan** - Use `/sp.tasks` to generate implementation tasks.

**Implementation will involve**:
1. Database migration for conversation tables
2. Model definitions (Conversation, Message, ToolCall)
3. OpenAI Assistant configuration
4. MCP tool adapter implementation
5. Chat endpoint with JWT authentication
6. Conversation and message services
7. Error handling and logging
8. Integration tests

**Use `/sp.tasks` to create detailed task list** →

---

## Verification Checklist

Before proceeding to `/sp.tasks`, verify:

- [x] Constitution Check passed (all 7 principles verified)
- [x] Research phase completed (all clarifications resolved)
- [x] Data model defined (3 new entities)
- [x] API contract specified (OpenAPI 3.0)
- [x] Quickstart guide created
- [x] Agent context updated with new technologies

**Status**: ✅ **READY FOR `/sp.tasks`**

---

## References

- **Specification**: `specs/005-ai-agent-chat/spec.md`
- **Research**: `specs/005-ai-agent-chat/research.md`
- **Data Model**: `specs/005-ai-agent-chat/data-model.md`
- **API Contract**: `specs/005-ai-agent-chat/contracts/chat-api.yaml`
- **Quickstart**: `specs/005-ai-agent-chat/quickstart.md`
- **Constitution**: `.specify/memory/constitution.md`

---

**Plan Status**: ✅ **COMPLETE** - All planning phases finished
