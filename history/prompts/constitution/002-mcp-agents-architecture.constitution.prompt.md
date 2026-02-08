---
id: 002
title: MCP + Agents Architecture Constitutional Amendment
stage: constitution
date: 2026-02-08
surface: agent
model: claude-sonnet-4-5
feature: none
branch: main
user: user
command: /sp.constitution
labels: ["constitution", "mcp", "agents", "architecture", "phase-3"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - .specify/memory/constitution.md
  - history/prompts/constitution/002-mcp-agents-architecture.constitution.prompt.md
tests:
  - N/A (constitution update)
---

## Prompt

Project: Todo AI Chatbot (Phase III – MCP + Agents Architecture)

Core principles:
- Spec-driven agentic development (all behavior derived from approved specs)
- Stateless server design (no in-memory conversational state)
- Tool-first AI interaction (agents act only via MCP tools)
- Deterministic execution (same inputs produce same tool behavior)
- Strong user isolation and security guarantees

Key standards:
- All task mutations must occur exclusively through MCP tools
- AI agents must not directly access the database
- Conversation state must be persisted and reconstructed from the database
- Each chat request must be independently executable
- Authentication is mandatory on all chat and tool operations
- Agent decisions must be traceable via recorded tool calls

Constraints:
- No manual code edits outside agent execution
- MCP tools must be stateless
- Backend must not store session or agent state in memory
- All state must be persisted in the database
- Development flow must follow:
  Write spec → Gen

## Response snapshot

Successfully amended the project constitution from version 1.0.0 to 2.0.0 to reflect the MCP + Agents architecture for Todo AI Chatbot (Phase III).

**Key Changes:**
1. Updated project title to "Todo AI Chatbot (Phase III - MCP + Agents Architecture)"
2. Enhanced core principles:
   - Spec-First → Spec-Driven Agentic Development (emphasizes agent behavior traceability)
   - Security by Default → Strong User Isolation & Security (multi-user focus)
   - Deterministic Agent Behavior → Deterministic Execution (expanded scope)
   - Clear Separation → Tool-First AI Interaction (NEW principle)
   - Explicit Error Handling → Agent Decision Traceability (enhanced)
3. Added MCP Tool Development Standards section
4. Added Stateless Server Design principle
5. Enhanced compliance review checklist
6. Updated technology stack to include MCP tools and stateless requirements

**Compliance Checklist:**
- ✅ No remaining placeholder tokens
- ✅ Version line matches report (2.0.0)
- ✅ Dates in ISO format (2026-02-08)
- ✅ Principles are declarative, testable, and use MUST/SHOULD appropriately
- ✅ Templates reviewed for alignment
- ✅ Sync Impact Report included

## Outcome

- ✅ Impact: Constitutional amendment establishing MCP + Agents architecture as foundational governance
- 🧪 Tests: N/A (constitution update)
- 📁 Files: Constitution updated to v2.0.0 with comprehensive MCP tool standards and stateless design principles
- 🔁 Next prompts: Consider creating project README.md to document MCP + Agents architecture for developers
- 🧠 Reflection: Successfully reoriented constitution from generic todo app to AI chatbot with MCP tools, emphasizing statelessness, traceability, and deterministic agent behavior

## Evaluation notes (flywheel)

- Failure modes observed: None - amendment process completed successfully
- Graders run and results (PASS/FAIL): N/A
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Consider adding ADR for MCP tool interface design before implementation
