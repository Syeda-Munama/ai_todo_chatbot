<!--
Sync Impact Report - Constitution Update
========================================
Version Change: 1.0.0 → 2.0.0
Change Type: MAJOR (Complete architectural reorientation to MCP + Agents)

Modified Principles:
  - Spec-First Development → Spec-Driven Agentic Development (enhanced)
  - Security by Default → Strong User Isolation & Security (enhanced)
  - Deterministic Agent Behavior → Deterministic Execution (expanded scope)
  - Zero Manual Coding → Zero Manual Coding (enhanced with MCP focus)
  - Clear Separation of Concerns → Tool-First AI Interaction (new principle)
  - Explicit Error Handling & Traceability → Agent Decision Traceability (refined)

Added Sections:
  - Tool-First AI Interaction Principle (new)
  - MCP Tool Standards (new subsection under key standards)
  - Stateless Server Requirements (new subsection under constraints)
  - Agent Decision Traceability (enhanced error handling)

Removed Sections: None

Templates Requiring Updates:
  ✅ spec-template.md - Reviewed, aligns with spec-driven agentic principle
  ✅ plan-template.md - Reviewed, aligns with constitution check requirement
  ✅ tasks-template.md - Reviewed, aligns with user story organization
  ✅ CLAUDE.md - Reviewed, agent workflow guidance aligns with principles
  ⚠ Project README.md - Needs update to reflect MCP + Agents architecture

Follow-up TODOs: None

Rationale: Major architectural shift to MCP + Agents architecture for Todo AI Chatbot,
emphasizing stateless design, tool-first AI interaction, and deterministic execution.
All agent behavior must be traceable through recorded tool calls.
-->

# Todo AI Chatbot Constitution (Phase III - MCP + Agents Architecture)

## Core Principles

### I. Spec-Driven Agentic Development (NON-NEGOTIABLE)

All agent behavior MUST be derived strictly from approved specifications. No agent action, tool invocation, or system modification may occur without explicit requirement traceability.

**Rules:**
- Every feature begins with `/sp.specify` to create spec.md
- Agent behavior MUST reference specific spec requirements (e.g., FR-001, US1)
- Implementation follows `/sp.plan` → `/sp.tasks` → `/sp.implement` workflow
- All agent decisions MUST be predictable based on spec + current state
- No "autonomous" agent actions beyond spec-defined authority
- Spec amendments require explicit user approval
- Agent capabilities MUST be defined in spec before use

**Rationale:** Ensures predictable, auditable agent behavior; prevents scope creep;
enables deterministic execution; maintains clear boundaries for AI agent authority.

### II. Strong User Isolation & Security (NON-NEGOTIABLE)

Multi-user security is fundamental. All operations MUST maintain strict user data isolation and mandatory authentication.

**Rules:**
- JWT authentication REQUIRED on every chat and tool operation
- User isolation MUST be enforced at database query level
- Task ownership MUST be validated on every backend operation
- AI agents MUST NOT directly access the database
- All task mutations MUST occur exclusively through MCP tools
- Passwords/secrets MUST be stored in `.env` files (never hardcoded)
- All user input MUST be validated and sanitized
- Security code reviewer agent MUST be invoked after auth/security implementations

**Rationale:** Multi-user AI chatbot requires strict security boundaries to prevent
unauthorized data access and ensure users can only interact with their own tasks.

### III. Tool-First AI Interaction (NON-NEGOTIABLE)

AI agents MUST interact with the system exclusively through MCP tools. No direct database access, no direct API calls, no bypassing tool interfaces.

**Rules:**
- All agent actions MUST be invoked as MCP tool calls
- MCP tools MUST be the exclusive interface for task mutations
- Agent capabilities MUST be exposed through well-defined tool schemas
- Each tool call MUST be recorded in the database for traceability
- Tools MUST be stateless (no session state in tool implementations)
- Agent decisions MUST be reconstructable from recorded tool calls
- No backend database access from agents (only through tools)

**Rationale:** Enables complete auditability of agent behavior; ensures security boundaries;
allows deterministic replay of conversations; provides clear interface contracts.

### IV. Stateless Server Design (NON-NEGOTIABLE)

The backend MUST NOT store conversational state or agent state in memory. All state MUST be persisted in the database.

**Rules:**
- Each chat request MUST be independently executable
- No in-memory session storage or agent state caching
- Conversation history MUST be persisted and reconstructed from database
- MCP tools MUST be stateless (operate only on provided parameters)
- Backend MUST load conversation context from database per request
- Agent decisions MUST be based on persisted state, not server-side memory
- Server restarts MUST NOT lose conversational state

**Rationale:** Enables horizontal scaling; ensures reliability; supports request replay
for debugging; prevents state inconsistency; simplifies deployment.

### V. Deterministic Execution (NON-NEGOTIABLE)

Agent behavior MUST be repeatable and predictable. Same inputs (conversation history + user message) MUST produce same tool behavior.

**Rules:**
- All agent decisions MUST be based on explicit specs and persisted state
- Agent decisions MUST be traceable via recorded tool calls
- Use MCP tools and CLI commands for information gathering (not internal knowledge)
- Document all architectural decisions in ADRs when significant
- Follow established patterns from existing codebase
- Avoid randomness or time-based variations in agent behavior
- Specialized review agents MUST be invoked automatically per CLAUDE.md guidelines
- Each conversation turn MUST be independently reproducible

**Rationale:** Enables debugging; facilitates testing; builds user trust; allows
audit trails; supports compliance requirements.

### VI. Zero Manual Coding

All code MUST be generated via Claude Code agents and skills. Manual coding is prohibited.

**Rules:**
- Use `/sp.implement` for feature implementation
- Use skills (auth-skill, database-skill, backend-api-development, frontend-page-builder) for specific tasks
- All code changes MUST go through agent review (security-code-reviewer, neon-db-reviewer, protected-route-reviewer, nextjs-app-router-reviewer)
- Manual edits only permitted for emergency hotfixes (must be documented in PHR)
- All changes MUST be committed with proper attribution to Claude
- No manual edits outside agent execution

**Rationale:** Maintains consistency; ensures review processes are followed; enables
full traceability; validates the spec-driven agentic approach.

### VII. Agent Decision Traceability

All agent decisions MUST be recorded and traceable through tool call history.

**Rules:**
- Every MCP tool invocation MUST be logged to database
- Tool calls MUST include: timestamp, user_id, conversation_id, tool_name, parameters, result
- Agent reasoning MUST be reconstructable from tool call sequence
- Conversation history MUST include both user messages and agent tool calls
- Backend MUST provide traceability endpoints for audit/debugging
- No silent agent actions or side effects

**Rationale:** Enables debugging; supports compliance; provides audit trail; facilitates
agent behavior analysis; improves user trust.

## Technology Stack Constraints

The following technology stack is FIXED and MUST NOT be changed without constitutional amendment:

**Frontend:**
- Framework: Next.js 16+ (App Router only, no Pages Router)
- Language: TypeScript
- Styling: Tailwind CSS (preferred) or CSS Modules
- State Management: React hooks + Server Components
- AI Integration: Client-side chat UI only (no agent logic in frontend)

**Backend:**
- Framework: Python FastAPI
- Language: Python 3.11+
- ORM: SQLModel (required for all database operations)
- Validation: Pydantic models
- Chat Processing: Stateless request handlers (no in-memory conversation state)
- MCP Integration: FastAPI endpoints that wrap MCP tool invocations

**Database:**
- Provider: Neon Serverless PostgreSQL
- Access: Via SQLModel ORM only (no raw SQL except migrations)
- Branching: Use Neon branches for development/staging
- State Persistence: All conversations, messages, and tool calls persisted

**MCP Tools:**
- Interface: Model Context Protocol (MCP) for AI agent interaction
- Statelessness: Tools MUST NOT maintain internal state
- Authentication: JWT validation on every tool invocation
- User Isolation: Tools MUST enforce user data boundaries

**Authentication:**
- Library: Better Auth
- Token Type: JWT (JSON Web Tokens)
- Storage: HTTP-only cookies (preferred) or localStorage with explicit justification

**Development Tools:**
- Spec-Driven: Claude Code + Spec-Kit Plus
- Version Control: Git with conventional commits
- Code Review: Automated via specialized agents
- Agent Traceability: Database logging of all tool calls

## Development Workflow

### Feature Development Lifecycle

1. **Specification** (`/sp.specify`)
   - Create spec.md with user stories (prioritized P1, P2, P3)
   - Define functional requirements (FR-001, FR-002, etc.)
   - Define agent capabilities and tool requirements
   - Establish success criteria
   - Get user approval

2. **Planning** (`/sp.plan`)
   - Create plan.md with technical approach
   - Design MCP tool interfaces and schemas
   - Define state persistence strategy
   - Generate research.md, data-model.md, contracts/
   - Run constitution check
   - Document architectural decisions (ADRs if significant)
   - Get user approval

3. **Task Generation** (`/sp.tasks`)
   - Create tasks.md organized by user story
   - Ensure each story is independently testable
   - Define clear acceptance criteria per task
   - Establish task dependencies
   - Include MCP tool implementation tasks

4. **Implementation** (`/sp.implement`)
   - Execute tasks in dependency order
   - Invoke specialized review agents automatically:
     - security-code-reviewer (auth/security code)
     - neon-db-reviewer (database schemas/operations)
     - protected-route-reviewer (FastAPI endpoints)
     - nextjs-app-router-reviewer (Next.js components)
   - Address all review findings before proceeding
   - Commit after each task or logical group
   - Ensure all agent actions are traceable

5. **Validation**
   - Test each user story independently
   - Verify all acceptance criteria met
   - Run integration tests (if specified)
   - Verify statelessness: restart server and validate conversation persistence
   - Verify determinism: replay conversation turns and check tool call sequences
   - Create PHR documenting the implementation

### Mandatory Review Gates

**After Authentication Implementation:**
- MUST invoke security-code-reviewer agent
- MUST invoke protected-route-reviewer agent
- MUST verify JWT validation logic
- MUST check password hashing implementation
- MUST verify user isolation enforcement

**After Database Schema Changes:**
- MUST invoke neon-db-reviewer agent
- MUST verify data integrity constraints
- MUST check user isolation at query level
- MUST validate migration scripts
- MUST verify conversation/message/tool_call table structures

**After MCP Tool Implementation:**
- MUST invoke protected-route-reviewer agent
- MUST verify statelessness (no tool-internal state)
- MUST verify user isolation enforcement
- MUST check input validation
- MUST validate error handling
- MUST verify tool call logging

**After API Endpoint Creation:**
- MUST invoke protected-route-reviewer agent
- MUST verify authentication enforcement
- MUST check input validation
- MUST validate error handling
- MUST verify stateless request handling

**After Frontend Component Creation:**
- MUST invoke nextjs-app-router-reviewer agent
- MUST verify image optimization (if images used)
- MUST check responsive design
- MUST validate TypeScript interfaces
- MUST verify no agent logic in frontend (UI only)

### MCP Tool Development Standards

All MCP tools MUST adhere to:

**Interface Requirements:**
- Tools MUST accept explicit parameters (no implicit context)
- Tools MUST validate user authentication (JWT)
- Tools MUST enforce user data isolation
- Tools MUST return structured responses (success/error)
- Tools MUST be idempotent where appropriate

**Statelessness Requirements:**
- Tools MUST NOT store session state
- Tools MUST NOT cache data between invocations
- Tools MUST operate only on provided parameters
- Tools MUST be independently executable per request

**Traceability Requirements:**
- Every tool invocation MUST be logged to database
- Logs MUST include: timestamp, user_id, tool_name, parameters, result
- Tool call history MUST be queryable for debugging
- Agent reasoning MUST be reconstructable from tool call sequence

**Security Requirements:**
- Tools MUST validate user permissions before operations
- Tools MUST enforce task ownership validation
- Tools MUST sanitize all inputs
- Tools MUST handle errors gracefully without exposing internals

### Prompt History Records (PHR)

Every significant user interaction MUST be recorded in a PHR:

**Routing:**
- Constitution work → `history/prompts/constitution/`
- Feature work → `history/prompts/<feature-name>/`
- General work → `history/prompts/general/`

**Required Fields:**
- Full user prompt (verbatim, not truncated)
- Agent response summary
- Stage (constitution, spec, plan, tasks, red, green, refactor, explainer, misc, general)
- Files created/modified
- Tests run/added
- Agent tool calls made (if applicable)

## Governance

### Constitutional Authority

This constitution supersedes all other development practices and guidelines. In case of conflict:

1. Constitution principles take precedence
2. Spec requirements take precedence over implementation preferences
3. Security requirements cannot be waived
4. Technology stack constraints cannot be violated
5. MCP tool statelessness cannot be compromised
6. Stateless server design cannot be bypassed

### Amendment Process

Constitutional amendments require:

1. **Proposal:** Document proposed change with rationale
2. **Impact Analysis:** Identify affected specs, plans, tasks, and code
3. **User Approval:** Explicit consent required
4. **Version Bump:** Follow semantic versioning (MAJOR.MINOR.PATCH)
5. **Migration Plan:** Document how existing work will be updated
6. **Template Sync:** Update all dependent templates and documentation
7. **Agent Retraining:** Update agent workflows if principles change

### Compliance Review

All implementations MUST verify compliance with:

- ✅ Spec-driven: Agent behavior traces to approved spec requirement
- ✅ Security: Authentication/authorization enforced on all operations
- ✅ Tool-first: All agent actions occur through MCP tools
- ✅ Stateless: No in-memory session or agent state
- ✅ Deterministic: Agent decisions reproducible from recorded tool calls
- ✅ Zero manual: Code generated via agents/skills
- ✅ Traceability: All agent decisions logged via tool calls
- ✅ User isolation: Data boundaries enforced at tool level
- ✅ Tech stack: No unauthorized technology substitutions
- ✅ Review gates: Specialized agents invoked as required

### Complexity Justification

Any violation of simplicity principles (e.g., adding unnecessary abstractions, introducing stateful components, bypassing MCP tools) MUST be justified in plan.md with:

- Why the complexity is needed
- What simpler alternative was considered
- Why the simpler alternative was rejected
- How statelessness is maintained
- How traceability is preserved

**Version**: 2.0.0 | **Ratified**: 2026-02-06 | **Last Amended**: 2026-02-08
